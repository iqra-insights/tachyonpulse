# Deployment and security

## Verified locally in the reference environment

- Python 3.12.16, FastAPI 0.141.1, httpx 0.28.1, Uvicorn 0.52.1.
- Offline HTML and React demo/live views passed browser smoke tests, including live report link, without page errors (see `docs/results/dashboard-browser-linux.txt`).
- React TypeScript production build passed (see `docs/results/react-build.txt`).
- FastAPI endpoint verification and temporary SQLite ingestion passed (see `docs/results/end-to-end-linux.txt`).
- Docker **not tested**: Docker executable not installed in the reference environment.
- External Tachyon PID attachment **not tested**.
- This is a local demonstration prototype, not a production security audit.

Windows local:
    python -m uvicorn backend.main:app --host 127.0.0.1 --port 9000

Optional Docker Desktop if installed:

    docker --version
    docker build -t tachyonpulse .
    docker run --rm -p 127.0.0.1:9000:9000 tachyonpulse

Open http://127.0.0.1:9000/. Capture actual output only. Container uses the dependency-free HTML dashboard; React build is optional on the host. SQLite writes use a local database; container removal loses that data unless a volume is configured.

Use localhost for the demo. `TP_API_KEY` protects POST endpoints, `TP_TOKEN` protects WebSocket; GET routes may reveal stack names and saved snapshots. Do not expose this prototype publicly without stronger authentication, authorization, TLS, rate limiting and careful retention. Never commit credentials, raw private production stacks, database files or .venv.
