"""Integration: REAL detector -> ingest -> EvidenceGraph ranks the real blocking function."""
import asyncio
import time
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from forensics.stall_detector import StallDetector


def blocking_call_in_async_code():
    time.sleep(0.08)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TP_DB", str(tmp_path / "t.db"))
    monkeypatch.delenv("TP_API_KEY", raising=False)
    return TestClient(app)


def _real_payload(n=3):
    async def run():
        d = StallDetector(threshold_ms=20)
        d.start(asyncio.get_running_loop())
        for _ in range(n):
            await asyncio.sleep(0.05)
            blocking_call_in_async_code()
        await asyncio.sleep(0.1)
        d.stop()
        return d.events
    ev = asyncio.run(run())
    return {"stalls": [{"start_ts": e.start_ts, "end_ts": e.end_ts, "duration_ms": e.duration_ms,
                        "stacks": [{"ts": x.ts, "frames": list(x.frames)} for x in e.stacks]} for e in ev],
            "requests": [{"ts": ev[0].start_ts, "path": "/blocking", "latency_ms": 90.0}]}


def test_real_detector_data_is_ranked(client):
    payload = _real_payload()
    assert len(payload["stalls"]) >= 3
    r = client.post("/api/ingest", json=payload)
    assert r.status_code == 200 and r.json()["stalls_added"] >= 3
    ev = client.get("/api/live/evidence").json()
    assert "blocking_call_in_async_code" in ev["suspects"][0]["function"]
    assert client.get("/api/live/flamegraph").json()["value"] > 0
    assert "Suspected bottlenecks" in client.get("/api/live/report").text


def test_ingest_is_idempotent(client):
    payload = _real_payload(2)
    first = client.post("/api/ingest", json=payload).json()["stalls_added"]
    again = client.post("/api/ingest", json=payload).json()
    assert first >= 2 and again["stalls_added"] == 0


def test_ingest_validation(client):
    bad = {"stalls": [{"start_ts": 1, "end_ts": 2, "duration_ms": -5, "stacks": []}]}
    assert client.post("/api/ingest", json=bad).status_code == 422
    empty_frames = {"stalls": [{"start_ts": 1, "end_ts": 2, "duration_ms": 5,
                                "stacks": [{"ts": 1, "frames": []}]}]}
    assert client.post("/api/ingest", json=empty_frames).status_code == 422
    assert client.post("/api/ingest", json={"stalls": "x"}).status_code == 422


def test_malicious_frame_is_escaped_in_report(client):
    evil = "<script>alert(1)</script>"
    client.post("/api/ingest", json={"stalls": [{"start_ts": 1, "end_ts": 2, "duration_ms": 50,
                "stacks": [{"ts": 1, "frames": ["main", evil]}] * 3}]})
    html = client.get("/api/live/report").text
    assert evil not in html and "&lt;script&gt;" in html


def test_api_key_protects_writes(client, monkeypatch):
    monkeypatch.setenv("TP_API_KEY", "s3cret")
    body = {"stalls": [], "requests": []}
    assert client.post("/api/ingest", json=body).status_code == 401
    assert client.post("/api/ingest", json=body, headers={"X-API-Key": "bad"}).status_code == 401
    assert client.post("/api/ingest", json=body, headers={"X-API-Key": "s3cret"}).status_code == 200
    assert client.post("/api/snapshots?scenario=normal").status_code == 401
    assert client.get("/api/health").status_code == 200  # reads stay open


def test_live_snapshot_and_pagination(client):
    assert client.post("/api/snapshots?scenario=live").status_code == 409  # nothing ingested yet
    client.post("/api/ingest", json=_real_payload(2))
    for _ in range(3):
        assert client.post("/api/snapshots?scenario=live").status_code == 200
    assert len(client.get("/api/snapshots?limit=2").json()) == 2
    assert len(client.get("/api/snapshots?limit=2&offset=2").json()) == 1


def test_live_websocket(client):
    client.post("/api/ingest", json=_real_payload(2))
    with client.websocket_connect("/ws/stream?scenario=live&interval=0.05&count=1") as ws:
        assert ws.receive_json()["tree"]["value"] > 0
