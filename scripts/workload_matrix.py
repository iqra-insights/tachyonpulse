"""Run a real, isolated sequential workload comparison and save measured evidence.

Run: python scripts/workload_matrix.py --out reports/workload-matrix.json
Optional: --ingest sends actual detector records to a running local backend.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import socket
import statistics
import subprocess
import sys
import time

import httpx

ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ("normal", "/normal", {}),
    ("blocking", "/blocking", {"ms": 80}),
    ("cpu", "/cpu", {"iterations": 1_500_000}),
    ("cpu_threaded", "/cpu-threaded", {"iterations": 1_500_000}),
    ("json", "/json", {"n": 60_000}),
)


def percentile(values, fraction):
    """Linear interpolation between adjacent sorted observations."""
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def overlaps(request, stall):
    """True for a positive intersection of two wall-clock time intervals."""
    start = request["ts"]
    end = start + request["latency_ms"] / 1000
    return max(start, stall["start_ts"]) < min(end, stall["end_ts"])


def summarize_case(requests, stalls):
    latencies = [r["latency_ms"] for r in requests]
    matched = {
        (s["start_ts"], s["end_ts"]): s
        for s in stalls if any(overlaps(r, s) for r in requests)
    }
    frames = sorted({
        sample["frames"][-1]
        for s in matched.values() for sample in s.get("stacks", [])
        if sample.get("frames")
    })
    return {
        "requests": len(requests),
        "requests_overlapping_stalls": sum(
            any(overlaps(r, s) for s in stalls) for r in requests
        ),
        "overlapping_stalls": len(matched),
        "total_overlapping_stall_ms": round(sum(s["duration_ms"] for s in matched.values()), 3),
        "latency_mean_ms": round(statistics.mean(latencies), 3) if latencies else None,
        "latency_p50_ms": round(percentile(latencies, .50), 3) if latencies else None,
        "latency_p95_ms": round(percentile(latencies, .95), 3) if latencies else None,
        "latencies_ms": [round(v, 3) for v in latencies],
        "stall_durations_ms": [round(s["duration_ms"], 3) for s in matched.values()],
        "sampled_last_frames": frames,
    }


def available_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def run_matrix(repeats, threshold_ms, ingest=False):
    port = available_port()
    url = f"http://127.0.0.1:{port}"
    env = {**os.environ, "TP_MONITOR": "1", "TP_THRESHOLD_MS": str(threshold_ms)}
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "simulator.app:app", "--host", "127.0.0.1",
         "--port", str(port), "--log-level", "warning"],
        cwd=ROOT, env=env,
    )
    try:
        with httpx.Client(timeout=30, trust_env=False) as client:
            for _ in range(150):
                if proc.poll() is not None:
                    raise RuntimeError("Simulator stopped before readiness.")
                try:
                    if client.get(url + "/_tp/stalls", timeout=.5).is_success:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(.1)
            else:
                raise RuntimeError("Simulator could not start.")
            for name, path, params in CASES:
                for _ in range(repeats):
                    client.get(url + path, params=params).raise_for_status()
                    time.sleep(.12)
                print(f"Completed {name}: {repeats} HTTP requests.", flush=True)
            # Allow the monitor to close the last stall, if one occurred.
            time.sleep(max(.25, threshold_ms / 1000 + .1))
            response = client.get(url + "/_tp/stalls/full")
            response.raise_for_status()
            data = response.json()
            if not data["enabled"]:
                raise RuntimeError("Stall detector is disabled.")
            response = client.get(url + "/_tp/requests")
            response.raise_for_status()
            paths = {path for _, path, _ in CASES}
            requests = [r for r in response.json() if r["path"] in paths]
            stalls = data["stalls"]
            cases = {}
            for name, path, params in CASES:
                rows = [r for r in requests if r["path"] == path]
                if len(rows) != repeats:
                    raise RuntimeError(f"{name}: expected {repeats} log records, got {len(rows)}")
                cases[name] = {"path": path, "parameters": params, **summarize_case(rows, stalls)}
            report = {
                "measured_at_utc": datetime.now(timezone.utc).isoformat(),
                "system": platform.system(),
                "os_release": platform.release(),
                "python": platform.python_version(),
                "threshold_ms": threshold_ms,
                "repeats_per_case": repeats,
                "mode": "Measured local in-process detector; sequential controlled workload",
                "total_workload_requests": len(requests),
                "detector_stalls": len(stalls),
                "unmatched_stalls": sum(not any(overlaps(r, s) for r in requests) for s in stalls),
                "cases": cases,
                "limitations": [
                    "Middleware latency uses wall-clock time; excludes client/network overhead.",
                    "Overlap is correlation, not proof of the root cause.",
                    "One stall can overlap multiple requests; per-case counts are not necessarily additive.",
                    "Small samples and scheduler/GIL noise limit percentile and threading conclusions.",
                    "This is an in-process experiment, not external PID attachment or production validation.",
                ],
            }
            if ingest:
                headers = {"X-API-Key": os.environ["TP_API_KEY"]} if os.getenv("TP_API_KEY") else {}
                response = client.post("http://127.0.0.1:9000/api/ingest", headers=headers,
                                       json={"requests": requests, "stalls": stalls})
                response.raise_for_status()
                report["ingest"] = response.json()
            return report
    finally:
        if proc.poll() is None:
            proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=4, choices=range(1, 21), metavar="1-20")
    parser.add_argument("--threshold-ms", type=float, default=20)
    parser.add_argument("--out", type=Path, default=Path("reports/workload-matrix.json"))
    parser.add_argument("--ingest", action="store_true", help="Send actual events to localhost:9000")
    args = parser.parse_args()
    if not 5 <= args.threshold_ms <= 500:
        parser.error("--threshold-ms must be between 5 and 500")
    try:
        report = run_matrix(args.repeats, args.threshold_ms, args.ingest)
    except (httpx.HTTPError, RuntimeError, OSError) as exc:
        raise SystemExit(f"Workload comparison failed: {exc}") from exc
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("\nCase             Requests   Overlap   Mean ms    P95 ms")
    for name, row in report["cases"].items():
        print(f"{name:16} {row['requests']:8} {row['requests_overlapping_stalls']:9}"
              f" {row['latency_mean_ms']:9.3f} {row['latency_p95_ms']:9.3f}")
    print(f"\nDetector stalls: {report['detector_stalls']}; unmatched: {report['unmatched_stalls']}")
    if "ingest" in report:
        print("Backend ingest:", report["ingest"])
    print("Saved:", args.out)


if __name__ == "__main__":
    main()
