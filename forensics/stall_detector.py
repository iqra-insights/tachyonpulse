"""Module 3: async event-loop stall detector (stdlib only, works on 3.12+ incl. 3.15).

How it works (analogy: a watchman checking a heartbeat):
  * A tiny coroutine on the event loop updates a heartbeat every `tick_ms`.
  * A separate watchdog THREAD (not blocked by the loop) watches the heartbeat.
  * If the heartbeat is late by > threshold, the loop is blocked. The watchdog grabs the
    loop thread's stack (sys._current_frames) *while it is blocked* = the evidence.
  * When the heartbeat resumes, the stall is closed and stored with duration + stacks.

Limitation: sampling every `poll_ms`; stalls shorter than threshold are not reported.
"""
import asyncio
import sys
import threading
import time
from dataclasses import dataclass, field
from profiler.adapter import InProcessSamplerAdapter
from profiler.models import StackSample


@dataclass
class StallEvent:
    start_ts: float
    end_ts: float
    duration_ms: float
    stacks: list[StackSample] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"start_ts": self.start_ts, "end_ts": self.end_ts,
                "duration_ms": round(self.duration_ms, 2),
                "samples": len(self.stacks),
                "top_frame": self.stacks[-1].frames[-1] if self.stacks else None}


class StallDetector:
    def __init__(self, threshold_ms: float = 20.0, tick_ms: float = 5.0,
                 poll_ms: float = 2.0, max_events: int = 500):
        self.threshold_ms, self.tick_ms, self.poll_ms = threshold_ms, tick_ms, poll_ms
        self.max_events = max_events
        self.events: list[StallEvent] = []
        self._beat = time.perf_counter()
        self._beat_wall = time.time()
        self._running = False
        self._loop_tid: int | None = None
        self._thread: threading.Thread | None = None
        self._task: asyncio.Task | None = None

    # ---- lifecycle -------------------------------------------------------
    def start(self, loop: asyncio.AbstractEventLoop | None = None) -> None:
        """Call from inside the running loop's thread (e.g. in a startup handler)."""
        loop = loop or asyncio.get_running_loop()
        self._loop_tid = threading.get_ident()
        self._running = True
        self._beat, self._beat_wall = time.perf_counter(), time.time()
        self._task = loop.create_task(self._heartbeat())
        self._thread = threading.Thread(target=self._watch, name="tp-stall-watchdog", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
        if self._thread:
            self._thread.join(timeout=1)

    # ---- internals -------------------------------------------------------
    async def _heartbeat(self) -> None:
        try:
            while self._running:
                self._beat, self._beat_wall = time.perf_counter(), time.time()
                await asyncio.sleep(self.tick_ms / 1000)
        except asyncio.CancelledError:
            pass

    def _watch(self) -> None:
        in_stall, beat_at_start, wall_at_start, stacks = False, 0.0, 0.0, []
        while self._running:
            time.sleep(self.poll_ms / 1000)
            beat, wall = self._beat, self._beat_wall
            late_ms = (time.perf_counter() - beat) * 1000 - self.tick_ms
            if not in_stall and late_ms >= self.threshold_ms:
                in_stall, beat_at_start, wall_at_start, stacks = True, beat, wall, []
            if in_stall:
                if beat != beat_at_start:  # heartbeat resumed -> close the stall
                    dur = (beat - beat_at_start) * 1000 - self.tick_ms
                    if dur >= self.threshold_ms:
                        self.events.append(StallEvent(wall_at_start + self.tick_ms / 1000,
                                                      wall, dur, stacks))
                        del self.events[:-self.max_events]
                    in_stall = False
                else:
                    frame = sys._current_frames().get(self._loop_tid)
                    if frame is not None:
                        stacks.append(StackSample(
                            ts=time.time(), frames=InProcessSamplerAdapter._frames(frame),
                            thread_id=self._loop_tid, thread_name="event-loop"))
