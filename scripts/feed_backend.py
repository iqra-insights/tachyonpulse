"""Send REAL stalls from the running simulator (TP_MONITOR=1) to the dashboard backend.

  terminal 1: $env:TP_MONITOR="1"; uvicorn simulator.app:app --port 8000
  terminal 2: uvicorn backend.main:app --port 9000
  terminal 3: python scripts/feed_backend.py      (then open /app/ and choose source 'live')
Idempotent: re-sending the same stalls does not duplicate them. Set TP_API_KEY if the backend uses it.
"""
import argparse
import os
import httpx

ap = argparse.ArgumentParser()
ap.add_argument("--sim", default="http://127.0.0.1:8000")
ap.add_argument("--backend", default="http://127.0.0.1:9000")
a = ap.parse_args()

full = httpx.get(f"{a.sim}/_tp/stalls/full", timeout=10, trust_env=False).json()
if not full["enabled"]:
    raise SystemExit("Simulator has no detector. Start it with TP_MONITOR=1.")
reqs = httpx.get(f"{a.sim}/_tp/requests", timeout=10, trust_env=False).json()
reqs = [{"ts": r["ts"], "path": r["path"], "latency_ms": r["latency_ms"]} for r in reqs]
headers = {"X-API-Key": os.environ["TP_API_KEY"]} if os.getenv("TP_API_KEY") else {}
r = httpx.post(f"{a.backend}/api/ingest", json={"stalls": full["stalls"], "requests": reqs}, headers=headers, timeout=30, trust_env=False)
print(r.status_code, r.json())
r.raise_for_status()
