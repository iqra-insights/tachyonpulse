import asyncio
import json
import time
from forensics.hung_snapshot import HealthWatcher, write_snapshot
from forensics.task_analyzer import snapshot_tasks, tasks_to_folded


async def inner():
    await asyncio.sleep(1)


async def middle():
    await inner()


async def test_await_chain_is_reconstructed():
    t = asyncio.create_task(middle(), name="worker-1")
    await asyncio.sleep(0.05)
    snap = {x["name"]: x for x in snapshot_tasks()}
    chain = snap["worker-1"]["await_chain"]
    assert chain[0].endswith("middle") and any(c.endswith("inner") for c in chain)
    assert any("middle;" in k or k.endswith("inner") for k in tasks_to_folded(list(snap.values())))
    t.cancel()


def test_snapshot_contains_threads(tmp_path):
    p = write_snapshot(tmp_path / "s.json", "unit test")
    data = json.loads(p.read_text())
    assert data["reason"] == "unit test" and data["threads"]


def test_health_watcher_writes_one_snapshot_then_rearms(tmp_path):
    state = {"ok": False}
    w = HealthWatcher(lambda: state["ok"], str(tmp_path), interval_s=0.01, failures=3)
    w.start()
    time.sleep(0.2)
    assert len(w.snapshots) == 1          # not a snapshot storm
    state["ok"] = True
    time.sleep(0.05)
    state["ok"] = False
    time.sleep(0.2)
    w.stop()
    assert len(w.snapshots) == 2          # re-armed after recovery
