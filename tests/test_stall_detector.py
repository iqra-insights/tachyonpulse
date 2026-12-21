import asyncio
import time
from forensics.stall_detector import StallDetector


async def test_detects_blocking_call_with_stack_evidence():
    d = StallDetector(threshold_ms=20)
    d.start()
    await asyncio.sleep(0.05)
    time.sleep(0.10)            # deliberate blocker inside the loop
    await asyncio.sleep(0.05)
    d.stop()
    assert len(d.events) == 1
    ev = d.events[0]
    assert 70 <= ev.duration_ms <= 200
    assert ev.stacks, "watchdog should have captured loop-thread stacks"
    assert any("test_detects_blocking_call" in f for f in ev.stacks[-1].frames)


async def test_no_false_alarm_for_well_behaved_loop():
    d = StallDetector(threshold_ms=20)
    d.start()
    for _ in range(20):
        await asyncio.sleep(0.01)
    d.stop()
    assert d.events == []
