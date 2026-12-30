from tests.test_ingest import _real_payload, client  # noqa: F401  (reuses the fixture)


def test_live_stalls_table_data(client):  # noqa: F811
    client.post("/api/ingest", json=_real_payload(3))
    rows = client.get("/api/live/stalls").json()
    assert len(rows) >= 3 and all(r["duration_ms"] >= 60 for r in rows)
    assert "blocking_call_in_async_code" in rows[0]["top_frame"]
