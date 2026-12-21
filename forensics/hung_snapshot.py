"""Module 4b: hung-process snapshot - dump all thread stacks (+ asyncio tasks) to JSON
when health checks keep failing. In-process version (no PID attach)."""
import json
import sys
import threading
import time
import traceback
from pathlib import Path


def dump_threads() -> list[dict]:
    names = {t.ident: t.name for t in threading.enumerate()}
    return [{"thread_id": tid, "name": names.get(tid),
             "stack": [l.rstrip() for l in traceback.format_stack(frame)]}
            for tid, frame in sys._current_frames().items()]


def write_snapshot(path: str | Path, reason: str, tasks: list[dict] | None = None) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"ts": time.time(), "reason": reason,
                                "threads": dump_threads(), "tasks": tasks or []}, indent=2))
    return path


class HealthWatcher:
    """Calls health_check() every interval_s; after `failures` consecutive failures (False or
    exception) writes ONE snapshot into out_dir, then waits for recovery before re-arming."""

    def __init__(self, health_check, out_dir: str, interval_s: float = 1.0, failures: int = 3):
        self.check, self.out_dir = health_check, Path(out_dir)
        self.interval_s, self.failures = interval_s, failures
        self.snapshots: list[Path] = []
        self._run = False
        self._thread: threading.Thread | None = None

    def start(self):
        self._run = True
        self._thread = threading.Thread(target=self._loop, name="tp-health-watcher", daemon=True)
        self._thread.start()

    def stop(self):
        self._run = False
        if self._thread:
            self._thread.join(timeout=2)

    def _ok(self) -> bool:
        try:
            return bool(self.check())
        except Exception:
            return False

    def _loop(self):
        bad, armed = 0, True
        while self._run:
            if self._ok():
                bad, armed = 0, True
            else:
                bad += 1
                if bad >= self.failures and armed:
                    p = self.out_dir / f"hung-{int(time.time()*1000)}.json"
                    self.snapshots.append(write_snapshot(p, f"{bad} consecutive health-check failures"))
                    armed = False
            time.sleep(self.interval_s)
