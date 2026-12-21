"""SQLite storage for snapshots and stall events (parameterised queries only)."""
import os
import sqlite3
import time
from contextlib import contextmanager


def db_path() -> str:
    return os.getenv("TP_DB", "tachyonpulse.db")


@contextmanager
def connect():
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    try:
        init(conn)
        yield conn
        conn.commit()
    finally:
        conn.close()


def init(conn) -> None:
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS snapshots(
        id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL,
        scenario TEXT NOT NULL, folded TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS stalls(
        id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL,
        duration_ms REAL NOT NULL, top_frame TEXT, samples INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS live(
        id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, key TEXT NOT NULL,
        payload TEXT NOT NULL, UNIQUE(kind, key));
    """)


def save_snapshot(scenario: str, folded: str) -> int:
    with connect() as c:
        return c.execute("INSERT INTO snapshots(ts, scenario, folded) VALUES (?,?,?)",
                         (time.time(), scenario, folded)).lastrowid


def list_snapshots(limit: int = 50, offset: int = 0) -> list[dict]:
    limit, offset = max(1, min(limit, 200)), max(0, offset)
    with connect() as c:
        return [dict(r) for r in c.execute(
            "SELECT id, ts, scenario, length(folded) AS bytes FROM snapshots "
            "ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset))]


def get_snapshot(snap_id: int) -> dict | None:
    with connect() as c:
        r = c.execute("SELECT * FROM snapshots WHERE id=?", (snap_id,)).fetchone()
        return dict(r) if r else None


def save_stalls(events: list[dict]) -> int:
    with connect() as c:
        c.executemany("INSERT INTO stalls(ts, duration_ms, top_frame, samples) VALUES (?,?,?,?)",
                      [(e["start_ts"], e["duration_ms"], e.get("top_frame"), e["samples"]) for e in events])
    return len(events)


def list_stalls() -> list[dict]:
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM stalls ORDER BY id DESC LIMIT 500")]


def save_live(kind: str, items: list[tuple[str, dict]]) -> int:
    """Idempotent: (kind, key) is unique, so re-sending the same batch adds nothing."""
    import json
    added = 0
    with connect() as c:
        for key, obj in items:
            cur = c.execute("INSERT OR IGNORE INTO live(kind, key, payload) VALUES (?,?,?)",
                            (kind, key, json.dumps(obj)))
            added += cur.rowcount
    return added


def load_live(kind: str, limit: int = 500) -> list[dict]:
    import json
    with connect() as c:
        rows = c.execute("SELECT payload FROM live WHERE kind=? ORDER BY id DESC LIMIT ?", (kind, limit)).fetchall()
    return [json.loads(r["payload"]) for r in reversed(rows)]
