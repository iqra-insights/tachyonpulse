# Review demo: 3–5 minutes

1. Open the existing GitHub main branch and show real commit history. State limitations: in-process fallback, external PID attach and Docker unverified, heuristic ranking.
2. Run `python -m pytest -q` and show the current actual result.
3. Terminal 1: `set TP_MONITOR=1` then `python -m uvicorn simulator.app:app --port 8000`.
4. Terminal 2: `python -m uvicorn backend.main:app --port 9000`.
5. Terminal 3: call `curl.exe "http://127.0.0.1:8000/blocking?ms=70"` repeatedly and run `python scripts\feed_backend.py`.
6. Open http://127.0.0.1:9000/, choose Live, click Refresh data. Show detected stall durations, sample stack and ranking. Click HTML report.
7. Re-run feed_backend.py: existing batch should add zero unless new requests/events have occurred.
8. Explain the benchmark results and uncertainty; show actual local outputs. Show the weight experiment and path validation. Finish with realistic future work.
9. For the social video use the Handbook's actual requirements. Record the real demo, not a simulated video of actions that never happened.
