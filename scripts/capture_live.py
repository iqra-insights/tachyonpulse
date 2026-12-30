"""Capture a controlled local workload into the active TachyonPulse dashboard.

Run the backend on port 9000 first, then: python scripts/capture_live.py
This launches a temporary monitored simulator and terminates only that process.
It does not ingest prerecorded or fabricated events.
"""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
import httpx

ROOT = Path(__file__).resolve().parents[1]


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def main():
    backend = "http://127.0.0.1:9000"
    headers = {"X-API-Key": os.environ["TP_API_KEY"]} if os.getenv("TP_API_KEY") else {}
    port = free_port()
    simulator = f"http://127.0.0.1:{port}"
    proc = None
    with httpx.Client(trust_env=False, timeout=10) as client:
        try:
            client.get(backend + "/api/health").raise_for_status()
            env = {**os.environ, "TP_MONITOR": "1", "TP_THRESHOLD_MS": "20"}
            proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "simulator.app:app",
                                     "--host", "127.0.0.1", "--port", str(port),
                                     "--log-level", "warning"], cwd=ROOT, env=env)
            for _ in range(150):
                if proc.poll() is not None:
                    raise RuntimeError("Simulator stopped unexpectedly.")
                try:
                    if client.get(simulator + "/_tp/stalls", timeout=0.5).is_success:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(.1)
            else:
                raise RuntimeError("Simulator could not start.")
            for duration in (45, 80, 125, 60, 180, 95, 55, 145):
                client.get(simulator + "/normal").raise_for_status()
                client.get(simulator + "/blocking", params={"ms": duration}).raise_for_status()
                print(f"Completed controlled {duration} ms blocking workload.", flush=True)
                time.sleep(.15)
            data = client.get(simulator + "/_tp/stalls/full")
            data.raise_for_status()
            data = data.json()
            reqs = client.get(simulator + "/_tp/requests")
            reqs.raise_for_status()
            if not data["enabled"]:
                raise RuntimeError("Monitor is disabled.")
            response = client.post(backend + "/api/ingest", headers=headers,
                                   json={"stalls": data["stalls"], "requests": reqs.json()},
                                   timeout=30)
            response.raise_for_status()
            print("Ingested actual detector records:", response.json())
            print("Open http://127.0.0.1:9000/ and select Live capture.")
        except (httpx.HTTPError, RuntimeError) as exc:
            raise SystemExit(f"Capture failed: {exc}") from exc
        finally:
            if proc is not None:
                if proc.poll() is None:
                    proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


if __name__ == "__main__":
    main()
