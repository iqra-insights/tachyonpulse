"""TachyonPulse backend: REST + WebSocket + dashboard host.

Two data sources:
  * /api/demo/*  - simulated profiles (always available, for demos)
  * /api/live/*  - stalls + requests INGESTED from a real StallDetector (POST /api/ingest)
Security: no endpoint attaches to an arbitrary PID. Set TP_API_KEY to protect all POST
endpoints (header X-API-Key) and TP_TOKEN for the WebSocket (?token=). Never commit secrets.
Run:  uvicorn backend.main:app --port 9000
"""
import asyncio
import os
import secrets
from pathlib import Path
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, StringConstraints
from analytics.flamegraph import folded_to_tree, samples_to_folded
from analytics.latency import summarize
from analytics.regression import diff_profiles
from analytics.report import build_report, render_html
from backend import db
from backend.demo import demo_profile, demo_stalls
from forensics.evidence_graph import EvidenceGraph
from forensics.stall_detector import StallEvent
from profiler.adapter import SimulatedAdapter
from profiler.models import FoldedProfile, StackSample
from profiler.stack_parser import parse_folded, to_folded

app = FastAPI(title="TachyonPulse API")
SCENARIOS = set(SimulatedAdapter.SCENARIOS)
ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "frontend" / "index.html"
REACT_DIST = ROOT / "frontend" / "react-app" / "dist"

Frame = Annotated[str, StringConstraints(max_length=200)]


class StackIn(BaseModel):
    ts: float
    frames: list[Frame] = Field(min_length=1, max_length=200)


class StallIn(BaseModel):
    start_ts: float
    end_ts: float
    duration_ms: float = Field(ge=0, le=3_600_000)
    stacks: list[StackIn] = Field(default_factory=list, max_length=2000)


class RequestIn(BaseModel):
    ts: float
    path: Annotated[str, StringConstraints(max_length=200)]
    latency_ms: float = Field(ge=0, le=3_600_000)


class IngestIn(BaseModel):
    stalls: list[StallIn] = Field(default_factory=list, max_length=500)
    requests: list[RequestIn] = Field(default_factory=list, max_length=5000)


def require_key(x_api_key: str | None = Header(default=None)) -> None:
    want = os.getenv("TP_API_KEY")
    if want and not (x_api_key and secrets.compare_digest(x_api_key, want)):
        raise HTTPException(401, "invalid or missing API key")


def _scenario(name: str) -> str:
    if name not in SCENARIOS:
        raise HTTPException(400, f"scenario must be one of {sorted(SCENARIOS)}")
    return name


def _live():
    stalls = [StallEvent(d["start_ts"], d["end_ts"], d["duration_ms"],
                         [StackSample(x["ts"], tuple(x["frames"])) for x in d["stacks"]])
              for d in db.load_live("stall")]
    return stalls, db.load_live("request", 5000)


def _live_profile() -> FoldedProfile:
    stalls, _ = _live()
    return samples_to_folded([s for st in stalls for s in st.stacks])


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return INDEX.read_text(encoding="utf-8") if INDEX.exists() else "<h1>TachyonPulse API</h1>"


@app.get("/api/health")
def health():
    return {"status": "ok"}


# ---------- demo (simulated) ----------
@app.get("/api/demo/flamegraph")
def flamegraph(scenario: str = "blocking", seed: int = 1):
    return folded_to_tree(demo_profile(_scenario(scenario), seed))


@app.get("/api/demo/folded")
def folded(scenario: str = "blocking", seed: int = 1):
    return {"folded": to_folded(demo_profile(_scenario(scenario), seed))}


@app.get("/api/demo/diff")
def diff(before: str = "normal", after: str = "blocking"):
    return diff_profiles(demo_profile(_scenario(before)), demo_profile(_scenario(after)))


@app.get("/api/demo/evidence")
def evidence(scenario: str = "blocking"):
    return EvidenceGraph().analyze(demo_stalls(_scenario(scenario)))


@app.get("/api/demo/report", response_class=HTMLResponse)
def report_html():
    ev = EvidenceGraph().analyze(demo_stalls("blocking"))
    rep = build_report(ev, summarize([10, 12, 11, 300, 14, 13]),
                       diff_profiles(demo_profile("normal"), demo_profile("blocking")),
                       {"mode": "SIMULATED DATA", "scenario": "blocking"})
    return render_html(rep)


# ---------- live (ingested from a real detector) ----------
@app.post("/api/ingest", dependencies=[Depends(require_key)])
def ingest(body: IngestIn):
    added_s = db.save_live("stall", [(f"{s.start_ts:.6f}", s.model_dump()) for s in body.stalls])
    added_r = db.save_live("request", [(f"{r.ts:.6f}|{r.path}", r.model_dump()) for r in body.requests])
    return {"stalls_added": added_s, "requests_added": added_r}


@app.get("/api/live/flamegraph")
def live_flamegraph():
    return folded_to_tree(_live_profile())


@app.get("/api/live/evidence")
def live_evidence():
    stalls, requests = _live()
    return EvidenceGraph().analyze(stalls, requests)


@app.get("/api/live/report", response_class=HTMLResponse)
def live_report():
    stalls, requests = _live()
    ev = EvidenceGraph().analyze(stalls, requests)
    lat = [r["latency_ms"] for r in requests] or [0.0]
    rep = build_report(ev, summarize(lat), [], {"mode": "LIVE (ingested)", "stalls": len(stalls)})
    return render_html(rep)


# ---------- snapshots ----------
@app.post("/api/snapshots", dependencies=[Depends(require_key)])
def create_snapshot(scenario: str = "blocking", seed: int = 1):
    if scenario == "live":
        text = "\n".join(f"{k} {v}" for k, v in _live_profile().stacks.items())
        if not text:
            raise HTTPException(409, "no live data ingested yet")
    else:
        text = to_folded(demo_profile(_scenario(scenario), seed))
    return {"id": db.save_snapshot(scenario, text)}


@app.get("/api/snapshots")
def snapshots(limit: int = 50, offset: int = 0):
    return db.list_snapshots(limit, offset)


@app.get("/api/snapshots/compare")
def compare_snapshots(a: int, b: int):
    sa, sb = db.get_snapshot(a), db.get_snapshot(b)
    if not sa or not sb:
        raise HTTPException(404, "snapshot not found")
    return diff_profiles(parse_folded(sa["folded"]), parse_folded(sb["folded"]))


@app.get("/api/snapshots/{snap_id}/flamegraph")
def snapshot_flamegraph(snap_id: int):
    snap = db.get_snapshot(snap_id)
    if not snap:
        raise HTTPException(404, "snapshot not found")
    return folded_to_tree(parse_folded(snap["folded"]))


@app.post("/api/stalls/demo-save", dependencies=[Depends(require_key)])
def save_demo_stalls():
    return {"saved": db.save_stalls([s.to_dict() for s in demo_stalls("blocking")])}


@app.get("/api/stalls")
def stalls_list():
    return db.list_stalls()


@app.websocket("/ws/stream")
async def stream(ws: WebSocket, scenario: str = "blocking", interval: float = 2.0,
                 count: int = 30, token: str = ""):
    expected = os.getenv("TP_TOKEN")
    if expected and token != expected:
        await ws.close(code=1008)
        return
    if scenario != "live" and scenario not in SCENARIOS:
        await ws.close(code=1008)
        return
    await ws.accept()
    try:
        for i in range(min(count, 1000)):
            tree = folded_to_tree(_live_profile() if scenario == "live"
                                  else demo_profile(scenario, seed=i))
            await ws.send_json({"seq": i, "tree": tree})
            await asyncio.sleep(max(interval, 0.01))
        await ws.close()
    except WebSocketDisconnect:
        pass


# React build (npm run build in frontend/react-app). Mounted last so API routes win.
if REACT_DIST.exists():
    app.mount("/app", StaticFiles(directory=REACT_DIST, html=True), name="react")
