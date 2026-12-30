"""Mid-review proof helper: does the stall detector catch a hidden 50 ms blocking call?

    python scripts/detection_proof.py            (starts the simulator itself on port 8766)

HONEST SCOPE: this proves the IN-PROCESS detector (TP_MONITOR=1). The mentor's wording
"without modifying the target code" needs the EXTERNAL Tachyon attach - verify that separately.
"""
import json
import os
import subprocess
import sys
import time
import httpx

PORT, BLOCK_MS, CALLS = 8766, 50, 5
env = {**os.environ, "TP_MONITOR": "1", "TP_THRESHOLD_MS": "20"}
srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "simulator.app:app", "--port", str(PORT),
                        "--log-level", "warning"], env=env)
base = f"http://127.0.0.1:{PORT}"
try:
    for _ in range(100):
        try:
            if httpx.get(base + "/health", timeout=0.5, trust_env=False).status_code == 200:
                break
        except Exception:
            time.sleep(0.1)
    for _ in range(CALLS):
        httpx.get(f"{base}/normal", trust_env=False).raise_for_status(); httpx.get(f"{base}/blocking?ms={BLOCK_MS}", trust_env=False).raise_for_status(); time.sleep(0.05)
    data = httpx.get(base + "/_tp/stalls", trust_env=False).json()
    stalls = data["stalls"]
    print(json.dumps(stalls, indent=2))
    hit = [s for s in stalls if s["duration_ms"] >= BLOCK_MS * 0.8]
    print(f"\nInjected {CALLS} x {BLOCK_MS} ms blockers; detector reported {len(hit)} matching stalls.")
    print("RESULT:", "DETECTED" if len(hit) >= CALLS - 1 else "NOT RELIABLY DETECTED")
finally:
    srv.terminate(); srv.wait(timeout=10)
