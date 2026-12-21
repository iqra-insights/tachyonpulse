# Demo script (5 minutes)
1. `uvicorn simulator.app:app --port 8000` with TP_MONITOR=1; call /normal -> no stall.
2. Call /blocking?ms=60 -> open /_tp/stalls -> show duration and top_frame.
3. Open dashboard (/app/): alert, flamegraph, suspects table, limitations.
4. Save two snapshots and compare (diff table).
5. Open /api/demo/report. State limitations honestly.
6. `python -m pytest -q` and show commit history.
My own words for each step: [..]
