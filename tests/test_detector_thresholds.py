import asyncio
import time
from forensics.stall_detector import StallDetector


async def test_blocker_shorter_than_threshold_is_ignored():
    d = StallDetector(threshold_ms=100)
    d.start()
    try:
        await asyncio.sleep(0.05)
        time.sleep(0.03)
        await asyncio.sleep(0.05)
    finally:
        d.stop()
    assert not d.events


async def test_two_separate_blockers_make_two_events():
    d = StallDetector(threshold_ms=20)
    d.start()
    try:
        for _ in range(2):
            await asyncio.sleep(0.05)
            time.sleep(0.08)
        await asyncio.sleep(0.05)
    finally:
        d.stop()
    assert len(d.events) == 2


async def test_low_threshold_catches_what_high_threshold_misses():
    low, high = StallDetector(threshold_ms=15), StallDetector(threshold_ms=150)
    low.start()
    high.start()
    try:
        await asyncio.sleep(0.05)
        time.sleep(0.06)
        await asyncio.sleep(0.05)
    finally:
        low.stop()
        high.stop()
    assert len(low.events) >= 1 and not high.events
