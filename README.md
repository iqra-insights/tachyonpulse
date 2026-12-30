# TachyonPulse

Explainable runtime forensics for Python asyncio services. Detect event-loop stalls, sample blocking stacks, rank suspected bottlenecks and inspect evidence in a local web dashboard.

[![tests](https://github.com/iqra-insights/tachyonpulse/actions/workflows/ci.yml/badge.svg)](https://github.com/iqra-insights/tachyonpulse/actions/workflows/ci.yml)

Infotact Solutions internship project — Iqra Siddiqui. This is an AI-assisted upgrade of the submitted starter project. The in-process implementation works as a local prototype; external Tachyon attachment and Docker deployment remain unverified.

## Features

| Component | Capability |
|---|---|
| Simulator | Async I/O, intentional blocking, CPU and JSON workloads |
| Detector | Heartbeat, watchdog, sampled stacks, threshold events |
| EvidenceGraph | Normalized configurable heuristic weights, framework filtering, reasons and confidence |
| API & storage | Validated live ingest, SQLite deduplication, flamegraph, stall table, snapshots and comparison |
| Hung snapshots | Read existing JSON snapshots through a safe filename API |
| Dashboard | Offline HTML view with demo/live source, sample flamegraph, ranking, auto-refresh and reports; optional React + TypeScript UI |
| Verification | 60 passing tests in reference Linux after console upgrade; controlled capture, detection, live proof and overhead scripts |

## Architecture

See [architecture.md](docs/architecture.md) for the diagram and module flow.

## Quick start (Windows Command Prompt)
Run commands from the repository root.

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn backend.main:app --port 9000
```

Open http://127.0.0.1:9000/ (no Node or external CDN needed). The updated console includes an event timeline, KPI cards, EvidenceGraph signal breakdown, compact/full flame graph, request latencies, filtering, CSV export and a saved benchmark panel. Choose a demo scenario, inspect stacks and open HTML report. For a controlled live capture, keep the backend running and run `python scripts\capture_live.py` in another activated terminal, then select Live capture. See [console upgrade](docs/CONSOLE_UPGRADE.md). Open http://127.0.0.1:9000/docs for API documentation.

For live data, open a second terminal (same directory, venv activated):

```cmd
set TP_MONITOR=1
python -m uvicorn simulator.app:app --port 8000
```

Third terminal, same directory and venv:

```cmd
curl.exe "http://127.0.0.1:8000/blocking?ms=70"
curl.exe "http://127.0.0.1:8000/blocking?ms=70"
curl.exe "http://127.0.0.1:8000/blocking?ms=70"
python scripts\feed_backend.py
```

Choose **Live · ingested detector** on the dashboard. Click Refresh data. The backend doesn't automatically pull simulator events.

Optional React dashboard (Node.js installed):

```cmd
cd frontend\react-app
npm ci
npm run build
cd ..\..
```

Restart backend and open http://127.0.0.1:9000/app/.

## Dashboard preview

Reference sandbox screenshot (simulated data):

![Demo dashboard](docs/img/dashboard.png)

[Live-ingest screenshot](docs/img/dashboard-live.png). Both the offline dashboard and optional React dashboard passed browser smoke tests in Linux; see [browser results](docs/results/dashboard-browser-linux.txt).

## Reproduce verification

```cmd
python -m pytest -q
python scripts\detection_proof.py
python scripts\weights_experiment.py
python scripts\live_proof.py
python scripts\overhead_compare.py --repeats 5 -n 1000 -c 20
```

## Reference results (Linux, 30 Dec 2026)

| Check | Result |
|---|---|
| pytest | 55 passed |
| 50 ms blocking proof | 5 of 5 duration-matching; 6 total events |
| Real ingest proof | 5 stalls, 6 requests; duplicate batch 0 new |
| Throughput off / on | 223.57 / 207.58 requests/s |
| Population stdev off / on | 16.73 / 46.48 requests/s |
| Relative degradation | 7.16%, within observed run-to-run variation |

Not Iqra's Windows results. The measured point estimate does not meet the <2% target; the spread is too high to establish a stable effect. See [baseline](docs/baseline.md), [detection proof](docs/detection-proof.md), [weight experiment](docs/evidencegraph-experiments.md), and raw `docs/results/`. Repeat on the local machine.

## Important limitations

- **In-process monitoring only** for the verified path. The Python 3.15 Tachyon adapter is unverified on the user's Windows Python 3.13.9.
- Rankings are heuristic correlations. Sampled stacks can omit short functions and include framework frames.
- Docker is untested. Use local-only development until access controls and retention are reviewed. API keys on POST and token on WebSocket are optional; GET routes can expose stack data.
- Contributions and dates must reflect real work, not backdated claims.

## Review materials

[Windows steps](docs/WINDOWS_START_HERE.md) · [Report](docs/report.md) · [PowerPoint](docs/TachyonPulse_Review.pptx) · [Weekly write-ups](docs/weekly-writeups.md) · [Viva notes](docs/viva-notes.md) · [Demo script](docs/demo-script.md) · [Daily plan](docs/DAILY_PLAN.md)

## Windows verification and console upgrade (30 Dec 2026)

Iqra ran the previous 55-test version on Windows Python 3.13.9 successfully. Her actual overhead result was 4.09% (107.32 OFF / 102.93 ON requests/s); the <2% target was not established. The updated console has 60 passing tests in reference Linux and browser verification using a real controlled capture. See [Windows verification](docs/results/windows-verification-2026-12-30.md) and [console guide](docs/CONSOLE_UPGRADE.md). Re-run the new code on Windows before claiming local verification.
