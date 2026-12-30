from fastapi.testclient import TestClient
from backend.main import app
from forensics.hung_snapshot import write_snapshot


def test_hung_snapshots_list_get_and_traversal(tmp_path, monkeypatch):
    monkeypatch.setenv("TP_HUNG_DIR", str(tmp_path))
    write_snapshot(tmp_path / "a.json", "health check failed 3 times")
    c = TestClient(app)
    rows = c.get("/api/hung").json()
    assert rows[0]["name"] == "a.json" and rows[0]["threads"] >= 1
    assert c.get("/api/hung/a.json").json()["reason"] == "health check failed 3 times"
    assert c.get("/api/hung/evil.txt").status_code == 400
    assert c.get("/api/hung/..%2Fa.json").status_code in (400, 404)
    assert c.get("/api/hung/missing.json").status_code == 404
