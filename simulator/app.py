"""Module 1: FastAPI workload simulator.

Run:  uvicorn simulator.app:app --port 8000
Set TP_MONITOR=1 to also start the event-loop stall detector inside this process.
"""
import asyncio
import os
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from simulator import workloads
from forensics.stall_detector import StallDetector

detector: StallDetector | None = None


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global detector
    if os.getenv("TP_MONITOR") == "1":
        detector = StallDetector(threshold_ms=float(os.getenv("TP_THRESHOLD_MS", "20")))
        detector.start(asyncio.get_running_loop())
    yield
    if detector:
        detector.stop()


app = FastAPI(title="TachyonPulse Workload Simulator", lifespan=lifespan)
REQUEST_LOG: list[dict] = []  # (ts, path, latency_ms) -> used by EvidenceGraph


@app.middleware("http")
async def record_latency(request, call_next):
    start = time.time()
    response = await call_next(request)
    if not request.url.path.startswith("/_tp"):
        REQUEST_LOG.append({"ts": start, "path": request.url.path,
                            "latency_ms": (time.time() - start) * 1000})
        del REQUEST_LOG[:-5000]
    return response


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/normal")
async def normal():
    await asyncio.sleep(0.01)  # proper async wait: loop stays free
    return {"kind": "normal"}


@app.get("/blocking")
async def blocking(ms: int = 50):
    workloads.blocking_sleep(ms)  # BAD on purpose: blocks event loop
    return {"kind": "blocking", "ms": ms}


@app.get("/cpu")
async def cpu(iterations: int = 300_000):
    return {"kind": "cpu", "result": workloads.cpu_burn(iterations)}  # blocks loop


@app.get("/cpu-threaded")
def cpu_threaded(iterations: int = 300_000):
    # plain `def` -> FastAPI runs it in a worker thread; loop stays free
    return {"kind": "cpu-threaded", "result": workloads.cpu_burn(iterations)}


@app.get("/json")
async def json_blocker(n: int = 20_000):
    return {"kind": "json", "items": workloads.parse_big_json_like(n)}


@app.get("/_tp/stalls")
async def stalls():
    if not detector:
        return {"enabled": False, "stalls": []}
    return {"enabled": True, "stalls": [s.to_dict() for s in detector.events]}


@app.get("/_tp/stalls/full")
async def stalls_full():
    """Stalls WITH stack evidence, in the format POST /api/ingest accepts."""
    if not detector:
        return {"enabled": False, "stalls": []}
    return {"enabled": True, "stalls": [
        {"start_ts": e.start_ts, "end_ts": e.end_ts, "duration_ms": e.duration_ms,
         "stacks": [{"ts": x.ts, "frames": list(x.frames)} for x in e.stacks]}
        for e in detector.events]}


@app.get("/_tp/requests")
async def requests_log():
    return REQUEST_LOG[-1000:]
