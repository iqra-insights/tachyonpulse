# TachyonPulse

**Explainable runtime forensics for Python asyncio services**: catches event-loop stalls, captures the blocking stack, and ranks suspected bottlenecks with confidence and limitations.

![tests](https://github.com/iqra-insights/tachyonpulse/actions/workflows/ci.yml/badge.svg)

Infotact Solutions internship project (Python Development, Group 28). Author: Iqra Siddiqui.
<!-- Add a dashboard screenshot here: docs/img/dashboard.png -->

## Architecture
```mermaid
flowchart LR
  S[Simulator FastAPI app<br/>+ StallDetector] -- /_tp/stalls/full --> F[scripts/feed_backend.py]
  F -- POST /api/ingest --> B[Backend FastAPI + SQLite]
  D[Demo profiles] --> B
  B --> E[EvidenceGraph ranking]
  B -- REST + WebSocket --> UI[React + TypeScript dashboard<br/>flamegraph, search, diff, live]
  B --> R[HTML report]
```

## What works (37 automated tests, Python 3.12; extra tested code for later days is in docs/DAILY_SNIPPETS.md)
| Feature | Where |
|---|---|
| Event-loop stall detector (heartbeat coroutine + watchdog thread, stack capture) | `forensics/stall_detector.py` |
| EvidenceGraph v1: score = 0.40 self-share + 0.25 consistency + 0.20 contrast + 0.15 request-overlap, with reasons, confidence, limitations | `forensics/evidence_graph.py` |
| Async task analyser (await chains), hung-process snapshot | `forensics/task_analyzer.py`, `hung_snapshot.py` |
| **Live ingest pipeline**: real detector data -> validated API -> SQLite (idempotent) -> ranking/flamegraph/report | `backend/main.py`, `scripts/feed_backend.py` |
| Snapshots, diff (regression), pagination, HTML report (escaped), WebSocket stream | `backend/`, `analytics/` |
| API-key auth on writes (`TP_API_KEY`), WebSocket token (`TP_TOKEN`), input validation, parameterised SQL | `backend/` |
| React + TypeScript dashboard (compiles with `tsc -b`) | `frontend/react-app/` |
| CI (GitHub Actions), Dockerfile | `.github/`, `Dockerfile` |

## Run
```powershell
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q                                   # 37 passed
cd frontend\react-app ; npm install ; npm run build ; cd ..\..
$env:TP_MONITOR="1"; uvicorn simulator.app:app --port 8000     # terminal 1
uvicorn backend.main:app --port 9000                           # terminal 2
curl.exe "http://127.0.0.1:8000/blocking?ms=70"                # terminal 3 (repeat a few times)
python scripts\feed_backend.py                                 # then open http://127.0.0.1:9000/app/ -> source "live"
```

## Honest limitations
- The detector runs **inside** the target process (needs one startup line). It is not the external, zero-code-change PID attach (Tachyon, Python 3.15). `scripts/tachyon_attach.py` is untested until verified on Python 3.15 (see `docs/tachyon-findings.md`).
- EvidenceGraph weights are heuristic, not validated on real services. Output is correlation, not proof. In the end-to-end run, framework frames (e.g. `routing.py:handle`) also ranked 2nd/3rd as "victims"; the ignore list needs tuning.
- Overhead: measure on your own machine (`scripts/overhead_compare.py --repeats 5`); see `docs/baseline.md`. Do not claim a figure you did not measure.
- Docker and cloud deployment are written but not tested.

## What I built vs team
Fill in honestly after the Work Distribution Document is final (see `docs/individual-contribution.md`).
