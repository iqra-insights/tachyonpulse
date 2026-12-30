# 50 ms blocker detection

## Reference verification (30 Dec 2026, AI-assisted Linux sandbox, Python 3.12.16)

Command: `python scripts/detection_proof.py`.

- 5 injected calls at 50 ms, threshold 20 ms.
- 5 duration-matching stalls (>=40 ms) reported; 6 events total.
- Matching durations: 49.18, 50.80, 48.98, 48.98, 48.00 ms.
- Four matching events had last sampled frame `workloads.py:blocking_sleep`. One had `selector_events.py:write`.
- Extra event: 34.27 ms, last frame `selectors.py:select`. It was not classified as matching.
- Result: DETECTED according to the script's count rule, not a validated precision/recall estimate.

Raw output: [detection-proof-linux.txt](results/detection-proof-linux.txt).
This establishes the in-process monitor on a controlled workload, not external PID attach. The detector estimates heartbeat delay, and the final sample can show framework activity.

## Windows reproduction

From the repository root after activating .venv:

    python scripts\detection_proof.py

Save the actual local output in a distinct Windows results file and summarize it. Do not copy the sandbox values as personal Windows measurements.
