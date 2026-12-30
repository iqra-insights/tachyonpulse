# TachyonPulse: Explainable Python Runtime Forensics
**Project report draft — Iqra Siddiqui, Infotact Solutions, Python Development, Group 28 (reported)**

## Executive summary
TachyonPulse is a local observability prototype that identifies delayed asyncio heartbeats, captures stack samples during stalls, ingests evidence into SQLite and ranks suspected bottlenecks. The implementation supports real in-process events and explicitly marked simulated demo data. The external Tachyon PID-attach requirement remains unverified. This version includes AI-assisted changes; the participant must validate locally and follow mentor guidance about attribution.

## Problem and objectives
An async function that performs synchronous blocking work delays other tasks on its event loop. A profiler must collect evidence during the delay without excessively disrupting the process. Goals: detect deliberate blockers, collect sample stacks and request latency, provide interpretable rankings, generate flame graphs, compare snapshots, and measure monitor overhead. The target of <2% overhead is an aspiration, not a verified result.

## Architecture and implementation
See [architecture](architecture.md). Simulator endpoints create controlled I/O, CPU and JSON workloads. StallDetector uses a heartbeat coroutine and independent watchdog. InProcessSamplerAdapter extracts root-to-leaf stacks. Folded stack parsing aggregates sample counts. The ingest API validates payloads and persists idempotently in SQLite. EvidenceGraph combines normalized self share, consistency, contrast and request overlap. The default weights are .40/.25/.20/.15; each is configurable and validated. The rank is an explanatory heuristic, not a probability. The offline HTML dashboard and optional React page render flame graphs, stalls, rankings and report links. Analytics provides latency summaries and profile diffs. The saved hung-process snapshot endpoint allows reading existing JSON files only, rejects invalid names and skips symlinks.

## Validation and results
Reference environment: Linux, Python 3.12.16. Base upload had 37 passing tests; the upgraded suite has 55 tests passing in the reference environment. See `docs/results/pytest-linux.txt`. React production build and offline HTML/React demo and live browser smoke checks passed. See `docs/results/dashboard-browser-linux.txt`. Real reference screenshots are in `docs/img/`. The in-process detector reported five matching stalls for five 50 ms injections, plus one 34.27 ms extraneous event. Four of the five matches had blocking_sleep as the last sampled frame. A separate live ingest run added five stalls and six request records, duplicate ingest added zero; the top suspect was workloads.py:blocking_sleep. These are reference measurements, **not measurements on Iqra's Windows machine**.

## Benchmark
Five OFF/ON pairs, 1,000 requests per run, concurrency 20. Off mean 223.57 requests/s (population standard deviation 16.73); on mean 207.58 (46.48). Point estimate of slowdown 7.16%. The difference is within the observed run-to-run spread, and the <2% target was not demonstrated. Repeat on Windows; see [baseline](baseline.md) and raw JSON.

## Weight experiment
Three heuristic sets on blocking, CPU and JSON demo profiles preserved the top candidate but changed scores, including zero scores for non-leaf frames under self-share only. There was no request log or baseline in this simulated comparison, so request overlap was zero. See [experiment](evidencegraph-experiments.md).

## Compatibility, security and deployment
The supplied Windows history reports Python 3.13.9 and a missing profiling.sampling module. The project targets Python 3.15 for Tachyon; actual external attach is not verified. Docker is not tested. API-key protection on POST, optional WebSocket token, parameterized SQL, safe snapshot filename validation and escaped report content provide basic safeguards, but GET routes expose operational data. Use localhost; add full auth, TLS and resource limits before production.

## Individual contribution
GitHub shows initial commit 16 Dec, project setup 21 Dec and parser edge-case tests 22 Dec. Refer to [contribution log](individual-contribution.md) and [work distribution](work-distribution.md). Later AI-assisted work requires participant review and acknowledgment under assignment rules. No backdated daily entries or personal measurements are asserted.

## Limitations and future work
Sampling precision depends on timing, CPU scheduling and GIL availability. The detector cannot attach to unrelated processes. Rankings may highlight victims instead of causes. Demo workloads cannot establish production accuracy. Benchmark variation is high. Next: repeat on local Windows, test Python 3.15 attach in an approved environment, add baseline/request-rich validation, tighten access control, verify Docker.

## References and reproducibility
- Existing [GitHub repository](https://github.com/iqra-insights/tachyonpulse).
- Source modules in this package, tests and raw reference output in `docs/results/`.
- Infotact project brief and supplied roadmap.
