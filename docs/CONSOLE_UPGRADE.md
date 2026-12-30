# TachyonPulse console upgrade — 30 December 2026

The default FastAPI dashboard at / is now a dependency-free responsive runtime observability console. It uses a single read-only /api/console?source=... call for counts, sample tree, ranking, latency and request records. Existing endpoints remain available. Simulated and ingested detector data are labeled separately; normal demo is a stack profile with no simulated stalls. Demo latency is intentionally not fabricated. The view shows recorded event durations, a selection inspector, inclusive sample flame graph with shared-prefix compaction/full-stack toggle, zoom and search, heuristic signal breakdown, endpoint latency, event search, duration filtering and CSV export. Refresh every five seconds is optional.

## Capture actual local evidence
Terminal 1 (active environment):
    python -m uvicorn backend.main:app --port 9000

Terminal 2 (same project / environment):
    python scripts\capture_live.py

The capture script uses a temporary localhost simulator with the detector enabled, calls /normal and eight varied-duration /blocking workloads, ingests actual recorded stalls and requests, and stops only its own simulator process. Then choose Live capture and Refresh. This is a controlled workload, not a production service. Keep the backend local.

The benchmark section reads reports/overhead.json (new local result), docs/results/overhead-windows.json or docs/results/overhead-linux.json as available. It labels the artifact and platform/version; it never assumes that a previous benchmark is a live result.

## Evidence and verification
- [Windows verification (30 Dec)](results/windows-verification-2026-12-30.md): actual supplied CMD output from the earlier 55-test version, detection, ingest, and 4.09% measured overhead.
- [Linux console regression tests](results/console-pytest-linux.txt) and [browser/capture test](results/console-browser-linux.txt).
- [Reference live dashboard](img/dashboard-console-reference.png) (actual Linux capture; benchmark panel uses supplied Windows summary for preview).
- On Windows, rerun python -m pytest -q and capture a new screenshot. Review the new code and disclose assistance before committing. Do not claim the reference screenshots or 60-test results as your own machine's verification.
- External PID attach and Docker are still unverified; heuristic ranking is not causal and the Windows overhead point estimate does not meet the target.
