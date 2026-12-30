"""Simulated-data mode: lets reviewers use the dashboard with no access to your machine."""
from forensics.stall_detector import StallEvent
from profiler.adapter import SimulatedAdapter
from analytics.flamegraph import samples_to_folded


def demo_samples(scenario: str, seed: int = 1, seconds: float = 3.0):
    return SimulatedAdapter(scenario, seed=seed, start_ts=1000.0).collect(seconds, 0.01)


def demo_profile(scenario: str, seed: int = 1):
    return samples_to_folded(demo_samples(scenario, seed))


def demo_stalls(scenario: str = "blocking", n: int = 5) -> list[StallEvent]:
    if scenario == "normal":
        return []
    return [StallEvent(1000 + i, 1000.3 + i, 300.0,
                       SimulatedAdapter(scenario, seed=i, start_ts=1000 + i).collect(0.3, 0.01))
            for i in range(n)]
