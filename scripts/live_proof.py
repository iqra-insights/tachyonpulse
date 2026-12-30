"""Start local processes, inject blockers, verify ingest, repeat and ranking."""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import httpx

ROOT = Path(__file__).resolve().parents[1]
BACKEND, SIM = "http://127.0.0.1:19000", "http://127.0.0.1:18000"


def ready(c, url, proc):
    for _ in range(100):
        if proc.poll() is not None:
            raise RuntimeError(f"process exited: {url}")
        try:
            if c.get(url, timeout=1).is_success:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.1)
    raise RuntimeError(f"not ready: {url}")


def main():
    with tempfile.TemporaryDirectory() as folder, httpx.Client(trust_env=False) as c:
        env = {**os.environ, "TP_DB": str(Path(folder) / "live.db"), "TP_MONITOR": "1",
               "TP_THRESHOLD_MS": "20"}
        servers = []
        try:
            for module, port, path in [("backend.main:app", 19000, "/api/health"),
                                       ("simulator.app:app", 18000, "/health")]:
                proc = subprocess.Popen([sys.executable, "-m", "uvicorn", module,
                                         "--port", str(port), "--log-level", "warning"],
                                        cwd=ROOT, env=env)
                servers.append(proc)
                ready(c, f"http://127.0.0.1:{port}{path}", proc)
            for _ in range(5):
                c.get(SIM + "/blocking?ms=70").raise_for_status()
                time.sleep(0.1)
            full = c.get(SIM + "/_tp/stalls/full").json()
            req = c.get(SIM + "/_tp/requests").json()
            headers = {"X-API-Key": env["TP_API_KEY"]} if env.get("TP_API_KEY") else {}
            body = {"stalls": full["stalls"], "requests": req}
            first = c.post(BACKEND + "/api/ingest", json=body, headers=headers)
            first.raise_for_status()
            print("Ingest:", first.json())
            second = c.post(BACKEND + "/api/ingest", json=body, headers=headers)
            second.raise_for_status()
            print("Repeat:", second.json())
            ev = c.get(BACKEND + "/api/live/evidence").json()
            print("Live evidence:", ev["stall_count"], "stalls; top suspect:",
                  ev["suspects"][0]["function"] if ev["suspects"] else "none")
            assert first.json()["stalls_added"] >= 4
            assert second.json() == {"stalls_added": 0, "requests_added": 0}
            assert len(c.get(BACKEND + "/api/live/stalls").json()) >= 4
            assert c.get(BACKEND + "/api/live/flamegraph").json()["value"] > 0
            assert "LIVE" in c.get(BACKEND + "/api/live/report").text
            assert "TachyonPulse" in c.get(BACKEND + "/").text
            print("PASS: ingest, idempotence, stall table, flamegraph, report and HTML route.")
        finally:
            for proc in servers:
                if proc.poll() is None:
                    proc.terminate()
            for proc in servers:
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


if __name__ == "__main__":
    main()
