from forensics.evidence_graph import EvidenceGraph
from forensics.stall_detector import StallEvent
from profiler.models import StackSample


def test_framework_frames_are_not_suspects():
    frames = ("main", "routing.py:handle", "_tasks.py:_run_coro", "workloads.py:blocking_sleep")
    samples = [StackSample(1.0 + i * 0.01, frames) for i in range(10)]
    res = EvidenceGraph().analyze([StallEvent(1.0, 1.1, 100.0, samples)])
    names = [x["function"] for x in res["suspects"]]
    assert names[0] == "workloads.py:blocking_sleep"
    assert "routing.py:handle" not in names and "_tasks.py:_run_coro" not in names
