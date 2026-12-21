"""Deliberate workloads. Each one is a known, labelled behaviour so detectors can be validated."""
import time


def blocking_sleep(ms: int) -> None:
    """Synchronous sleep. Called inside `async def` it blocks the whole event loop."""
    time.sleep(ms / 1000)


def cpu_burn(iterations: int) -> int:
    """Pure-Python CPU work (no GIL release)."""
    total = 0
    for i in range(iterations):
        total += (i * i) % 7
    return total


def parse_big_json_like(n: int) -> int:
    """Stand-in for a rogue synchronous json.loads() on a big payload."""
    import json
    payload = json.dumps([{"id": i, "v": "x" * 20} for i in range(n)])
    return len(json.loads(payload))
