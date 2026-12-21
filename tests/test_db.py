import pytest
from fastapi.testclient import TestClient
from backend.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TP_DB", str(tmp_path / "t.db"))
    return TestClient(app)


def test_snapshot_roundtrip_and_compare(client):
    a = client.post("/api/snapshots?scenario=normal").json()["id"]
    b = client.post("/api/snapshots?scenario=blocking").json()["id"]
    assert [s["id"] for s in client.get("/api/snapshots").json()] == [b, a]
    assert client.get(f"/api/snapshots/{b}/flamegraph").json()["value"] > 0
    diff = client.get(f"/api/snapshots/compare?a={a}&b={b}").json()
    assert diff[0]["regressed"] is True


def test_missing_snapshot_is_404(client):
    assert client.get("/api/snapshots/999/flamegraph").status_code == 404
    assert client.get("/api/snapshots/compare?a=1&b=2").status_code == 404


def test_stalls_persist(client):
    assert client.post("/api/stalls/demo-save").json()["saved"] == 5
    rows = client.get("/api/stalls").json()
    assert len(rows) == 5 and rows[0]["duration_ms"] == 300.0


def test_sql_injection_attempt_is_harmless(client):
    r = client.get("/api/snapshots/1;DROP TABLE snapshots/flamegraph")
    assert r.status_code in (404, 422)
    assert client.get("/api/snapshots").status_code == 200
