import time
import httpx
from simulator.app import app
from forensics.stall_detector import StallDetector
from forensics.evidence_graph import EvidenceGraph


async def _client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


async def test_endpoints_respond():
    async with await _client() as c:
        for path in ("/health", "/normal", "/blocking?ms=5", "/cpu?iterations=1000",
                     "/cpu-threaded?iterations=1000", "/json?n=100"):
            assert (await c.get(path)).status_code == 200


async def test_blocking_endpoint_is_slow_normal_is_fast():
    async with await _client() as c:
        t = time.perf_counter(); await c.get("/blocking?ms=50"); slow = time.perf_counter() - t
        t = time.perf_counter(); await c.get("/normal"); fast = time.perf_counter() - t
    assert slow >= 0.05 and fast < slow


async def test_end_to_end_detects_and_ranks_blocking_route():
    import asyncio
    d = StallDetector(threshold_ms=20)
    d.start()
    async with await _client() as c:
        for _ in range(3):
            await c.get("/normal")
            await c.get("/blocking?ms=60")
            await asyncio.sleep(0.02)
        reqs = (await c.get("/_tp/requests")).json()
    d.stop()
    assert len(d.events) >= 3
    res = EvidenceGraph().analyze(d.events, reqs)
    top = [s["function"] for s in res["suspects"][:3]]
    assert any("blocking_sleep" in f or "blocking" in f for f in top), top
