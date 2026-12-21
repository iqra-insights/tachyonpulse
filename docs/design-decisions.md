# Design decisions (read before viva)
1. **Watchdog thread, not another coroutine.** A blocked loop cannot report its own blocking, so a separate thread watches the heartbeat and reads the loop thread's stack with `sys._current_frames()`. Trade-off: in-process, small overhead, needs a startup line.
2. **Adapter interface for stack sources** (`profiler/adapter.py`). Simulated, in-process and (later) Tachyon data all become the same `StackSample`, so analysis code does not change.
3. **EvidenceGraph uses four signals**, not just "most frequent frame": leaf share (who was executing), consistency across stalls, contrast against baseline, and overlap with slow requests. Weights are design choices, not fitted. The output carries confidence and limitations on purpose.
4. **Ingest is idempotent** (UNIQUE kind+key, INSERT OR IGNORE) so the feeder can be re-run safely. All payloads are validated by pydantic limits (frame length, counts, non-negative durations).
5. **Security**: no endpoint attaches to arbitrary PIDs; writes need `X-API-Key` when `TP_API_KEY` is set; SQL is parameterised; report HTML escapes all text (tested with a script-tag frame).
6. **Honesty over polish**: simulated vs live data is labelled in the UI; unverified parts (Tachyon, Docker) are marked as such.
