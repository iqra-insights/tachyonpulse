> Historical starter material. The current upgrade, dates, and verification are in README.md, docs/WINDOWS_START_HERE.md and docs/DAILY_PLAN.md. Do not rely on older planned dates or test counts.

Week 1 (5-11 Dec): Set up project structure and virtual environment. Built a FastAPI workload simulator with normal, blocking (time.sleep inside async def), CPU-heavy and JSON-parsing endpoints. Implemented a folded-stack parser, a profiler adapter interface (simulated and in-process samplers), and an event-loop stall detector that captures the blocked thread's stack. Added pytest tests. Next: verify Python 3.15 Tachyon attach, async-aware stacks, React flamegraph.
(Edit to match what YOU actually ran and understood before saving it on the dashboard.)
