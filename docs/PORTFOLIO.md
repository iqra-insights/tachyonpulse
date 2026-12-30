> Historical starter material. The current upgrade, dates, and verification are in README.md, docs/WINDOWS_START_HERE.md and docs/DAILY_PLAN.md. Do not rely on older planned dates or test counts.

# Portfolio kit: use ONLY true statements; fill [brackets] with YOUR measured numbers
GitHub polish: pin the repo; topics `python fastapi asyncio observability profiling react typescript sqlite`; screenshot in README; CI badge green; honest limitations section; commit messages `feat:`/`fix:`/`test:`/`docs:`.

Resume bullets (edit to reality):
- Built an asyncio event-loop stall detector (heartbeat + watchdog thread) in Python that captures the blocking stack; verified on [N] injected 50 ms blockers ([N]/[N] detected).
- Designed EvidenceGraph, an explainable ranking of suspected bottlenecks (leaf share, consistency, baseline contrast, request overlap) with confidence levels and stated limitations.
- Developed FastAPI backend (validated, idempotent ingest, API-key auth, SQLite, WebSocket) and a React/TypeScript flamegraph dashboard; [N] pytest tests with GitHub Actions CI.
- Measured monitor overhead over [N] repeats: [X +/- Y]% on [machine/OS/Python] (target <2%: [met/not met]).

LinkedIn draft (add screenshot; claim only finished work):
"At Infotact Solutions I worked on TachyonPulse, a Python async profiling project. My part: a stall detector for event-loop blocking calls and EvidenceGraph, which ranks suspected bottlenecks with evidence and limitations (correlation, not proof). Built with FastAPI, asyncio, SQLite, React + TypeScript. Biggest lesson: [your real lesson]. Code: https://github.com/iqra-insights/tachyonpulse #python #asyncio #observability #internship"

Interview story: problem -> design choice (watchdog thread) -> a bug you hit and fixed (e.g. framework frames ranked as suspects) -> a measured result -> an honest limitation.
