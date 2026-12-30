"""Module 12b: compare throughput with the stall detector OFF vs ON (in-process monitor).

    python scripts/overhead_compare.py --repeats 5 -n 1000 -c 20

NOTE: this measures the overhead of OUR in-process stall detector only. Overhead of the
external Tachyon sampler must be measured separately once real attach is verified.
Results depend on your machine; report repeats, versions, and the spread (not one run).
"""
import argparse
import asyncio
import json
import os
import platform
import statistics
import subprocess
import sys
import time
import httpx
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analytics.benchmark import run_load

PORT = 8765


def start(monitor: bool):
    env = {**os.environ, "TP_MONITOR": "1" if monitor else "0"}
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "simulator.app:app", "--port", str(PORT),
                          "--log-level", "warning"], env=env)
    for _ in range(100):
        try:
            if httpx.get(f"http://127.0.0.1:{PORT}/health", timeout=0.5, trust_env=False).status_code == 200:
                return p
        except Exception:
            time.sleep(0.1)
    p.kill()
    raise RuntimeError("server did not start")


def measure(monitor: bool, n: int, c: int) -> dict:
    p = start(monitor)
    try:
        return asyncio.run(run_load(f"http://127.0.0.1:{PORT}/normal", n, c))
    finally:
        p.terminate(); p.wait(timeout=10)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("-n", type=int, default=500)
    ap.add_argument("-c", type=int, default=20)
    ap.add_argument("--out", default="reports/overhead.json")
    a = ap.parse_args()
    if min(a.repeats, a.n, a.c) < 1:
        ap.error("repeats, requests and concurrency must be positive")
    runs = {"off": [], "on": []}
    for i in range(a.repeats):          # interleave to reduce drift bias
        for mode in ("off", "on"):
            r = measure(mode == "on", a.n, a.c)
            if r["errors"]:
                raise RuntimeError(f"benchmark had {r['errors']} HTTP errors; results invalid")
            runs[mode].append(r)
            print(f"run {i+1} monitor={mode}: {r['throughput_rps']:.0f} rps, p99 {r['p99_ms']:.1f} ms")
    off = [r["throughput_rps"] for r in runs["off"]]
    on = [r["throughput_rps"] for r in runs["on"]]
    degr = (statistics.mean(off) - statistics.mean(on)) / statistics.mean(off) * 100
    summary = {"python": sys.version.split()[0], "platform": platform.platform(),
               "repeats": a.repeats, "requests_per_run": a.n, "concurrency": a.c,
               "rps_off_mean": statistics.mean(off), "rps_on_mean": statistics.mean(on),
               "rps_off_stdev": statistics.pstdev(off), "rps_on_stdev": statistics.pstdev(on),
               "throughput_degradation_pct": degr,
               "note": "Target <2% is a goal; compare degradation against run-to-run stdev."}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump({"summary": summary, "runs": runs}, open(a.out, "w"), indent=2)
    print(json.dumps(summary, indent=2))
