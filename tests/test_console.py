from fastapi.testclient import TestClient
from backend.main import app


def test_demo_console():
    with TestClient(app) as client:
        data = client.get("/api/console?source=blocking").json()
        assert data["kind"] == "simulated" and data["source"] == "blocking"
        assert len(data["stalls"]) == data["evidence"]["stall_count"]
        assert data["tree"]["value"] > 0
        assert data["requests"] == [] and data["latency"]["count"] == 0
        assert client.get("/api/console?source=unknown").status_code == 400


def test_empty_live_console(monkeypatch, tmp_path):
    monkeypatch.setenv("TP_DB", str(tmp_path / "test.db"))
    with TestClient(app) as client:
        data = client.get("/api/console?source=live").json()
        assert data["kind"] == "ingested"
        assert data["stalls"] == [] and data["tree"]["value"] == 0
        assert data["latency"]["count"] == 0


def test_live_console_with_ingest(monkeypatch, tmp_path):
    monkeypatch.setenv("TP_DB", str(tmp_path / "test.db"))
    monkeypatch.delenv("TP_API_KEY", raising=False)
    body = {"stalls": [{"start_ts": 100.0, "end_ts": 100.07, "duration_ms": 70,
                        "stacks": [{"ts": 100.02, "frames": ["root", "test:blocker"]}]}],
            "requests": [{"ts": 100, "path": "/blocking", "latency_ms": 71}]}
    with TestClient(app) as client:
        assert client.post("/api/ingest", json=body).json()["stalls_added"] == 1
        d = client.get("/api/console?source=live").json()
        assert d["evidence"]["stall_count"] == 1
        assert d["stalls"][0]["duration_ms"] == 70
        assert d["latency"]["p95_ms"] == 71 and len(d["requests"]) == 1
        assert d["tree"]["value"] == 1


def test_normal_has_no_scripted_stalls():
    with TestClient(app) as client:
        d = client.get("/api/console?source=normal").json()
        assert d["kind"] == "simulated" and d["evidence"]["stall_count"] == 0
        assert d["tree"]["value"] > 0 and d["requests"] == []


def test_saved_benchmark_fallback(monkeypatch, tmp_path):
    from backend import main
    import json
    monkeypatch.setattr(main, "ROOT", tmp_path)
    (tmp_path / "reports").mkdir()
    (tmp_path / "docs/results").mkdir(parents=True)
    (tmp_path / "reports/overhead.json").write_text("invalid")
    summary = {"rps_off_mean": 100, "rps_on_mean": 95, "rps_off_stdev": 3,
               "rps_on_stdev": 4, "throughput_degradation_pct": 5}
    (tmp_path / "docs/results/overhead-windows.json").write_text(json.dumps({"summary": summary}))
    assert main._saved_benchmark()["rps_on_mean"] == 95
    assert main._saved_benchmark()["artifact"] == "docs/results/overhead-windows.json"
