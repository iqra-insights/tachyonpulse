# Architecture (v1)
Target app (FastAPI/asyncio) -> [StallDetector: heartbeat task + watchdog thread] -> StallEvent(+stack samples)
Profiler adapters (Simulated | InProcess | Tachyon) -> StackSample / folded profile
Request log (middleware) + StallEvents + samples -> EvidenceGraph -> ranked suspects (score parts, confidence, reasons, limitations)
Two folded profiles -> analytics.regression -> differential result
Planned: backend WebSocket streaming -> React + d3-flame-graph dashboard -> HTML/JSON report.

Interfaces: `StackSample(ts, frames root->leaf, thread, task)`, `StallEvent(start_ts, end_ts, duration_ms, stacks)`,
`FoldedProfile(stacks: "a;b;c" -> count)`. Teammates' modules (PID wrapper, dashboard) should emit/consume these.
