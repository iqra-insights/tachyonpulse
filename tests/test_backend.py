import pytest
from fastapi.testclient import TestClient
from backend.main import app
from analytics.flamegraph import folded_to_tree
from analytics.report import build_report, render_html
from profiler.stack_parser import parse_folded

client = TestClient(app)


def test_tree_values_add_up():
    t = folded_to_tree(parse_folded("a;b 3\na;c 2\nd 5"))
    assert t["value"] == 10 and {c["name"] for c in t["children"]} == {"a", "d"}
    a = next(c for c in t["children"] if c["name"] == "a")
    assert a["value"] == 5


def test_api_endpoints():
    assert client.get("/api/health").json()["status"] == "ok"
    tree = client.get("/api/demo/flamegraph?scenario=blocking").json()
    assert tree["value"] > 0 and tree["children"]
    ev = client.get("/api/demo/evidence").json()
    assert ev["suspects"] and ev["limitations"]
    assert client.get("/api/demo/diff?before=normal&after=blocking").json()[0]["regressed"]
    assert client.get("/api/demo/flamegraph?scenario=nope").status_code == 400
    assert "Suspected bottlenecks" in client.get("/api/demo/report").text


def test_dashboard_served():
    r = client.get("/")
    assert r.status_code == 200 and "TachyonPulse" in r.text


def test_websocket_streams_snapshots():
    with client.websocket_connect("/ws/stream?count=2&interval=0.01") as ws:
        assert ws.receive_json()["seq"] == 0
        assert ws.receive_json()["seq"] == 1


def test_websocket_requires_token_when_configured(monkeypatch):
    monkeypatch.setenv("TP_TOKEN", "secret")
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/stream?count=1&interval=0.01") as ws:
            ws.receive_json()
    with client.websocket_connect("/ws/stream?count=1&interval=0.01&token=secret") as ws:
        assert ws.receive_json()["seq"] == 0


def test_report_escapes_html():
    ev = {"suspects": [{"function": "<script>x</script>", "score": 1, "confidence": "low",
                        "reasons": ["r"]}], "limitations": ["l"]}
    out = render_html(build_report(ev))
    assert "<script>x</script>" not in out and "&lt;script&gt;" in out


def test_react_build_is_served_when_present():
    from backend.main import REACT_DIST
    r = client.get("/app/")
    if REACT_DIST.exists():
        assert r.status_code == 200 and "root" in r.text
    else:
        assert r.status_code == 404
