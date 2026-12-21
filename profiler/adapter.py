"""Module 2a: interchangeable profiler adapter.

Anything that can produce StackSamples implements ProfilerAdapter, so the rest of the
system does not care whether data is simulated, from sys._current_frames, or real Tachyon.
"""
import random
import sys
import threading
import time
from abc import ABC, abstractmethod
from profiler.models import StackSample


class ProfilerAdapter(ABC):
    name = "base"

    @abstractmethod
    def collect(self, duration_s: float, interval_s: float = 0.01) -> list[StackSample]: ...


class SimulatedAdapter(ProfilerAdapter):
    """Deterministic fake samples (seeded). Used when real PID attach is unavailable."""
    name = "simulated"

    SCENARIOS = {
        "blocking": [("main", "uvicorn.run", "app.blocking", "workloads.blocking_sleep", "time.sleep")],
        "cpu": [("main", "uvicorn.run", "app.cpu", "workloads.cpu_burn")],
        "json": [("main", "uvicorn.run", "app.json_blocker", "workloads.parse_big_json_like", "json.loads")],
        "normal": [("main", "uvicorn.run", "asyncio.run_forever", "select.select")],
    }

    def __init__(self, scenario: str = "blocking", seed: int = 1, start_ts: float | None = None):
        self.scenario, self.seed, self.start_ts = scenario, seed, start_ts

    def collect(self, duration_s: float, interval_s: float = 0.01) -> list[StackSample]:
        rng = random.Random(self.seed)
        t0 = self.start_ts if self.start_ts is not None else time.time()
        stacks = self.SCENARIOS[self.scenario]
        idle = self.SCENARIOS["normal"][0]
        out = []
        for i in range(int(duration_s / interval_s)):
            frames = rng.choice(stacks) if rng.random() < 0.8 else idle
            out.append(StackSample(ts=t0 + i * interval_s, frames=tuple(frames),
                                   thread_id=1, thread_name="MainThread"))
        return out


class InProcessSamplerAdapter(ProfilerAdapter):
    """Real sampler for the *current* process using sys._current_frames() (stdlib only)."""
    name = "in-process"

    def __init__(self, skip_self: bool = True):
        self.skip_self = skip_self

    @staticmethod
    def _frames(frame) -> tuple[str, ...]:
        out = []
        while frame:
            code = frame.f_code
            out.append(f"{code.co_filename.split('/')[-1].split(chr(92))[-1]}:{code.co_name}")
            frame = frame.f_back
        return tuple(reversed(out))

    def collect(self, duration_s: float, interval_s: float = 0.01) -> list[StackSample]:
        names = {t.ident: t.name for t in threading.enumerate()}
        me = threading.get_ident()
        end, out = time.time() + duration_s, []
        while time.time() < end:
            now = time.time()
            for tid, frame in sys._current_frames().items():
                if self.skip_self and tid == me:
                    continue
                out.append(StackSample(ts=now, frames=self._frames(frame),
                                       thread_id=tid, thread_name=names.get(tid)))
            time.sleep(interval_s)
        return out
