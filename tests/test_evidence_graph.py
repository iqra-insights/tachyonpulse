from forensics.evidence_graph import EvidenceGraph
from forensics.stall_detector import StallEvent
from profiler.adapter import SimulatedAdapter


def _stalls(n=4):
    out = []
    for i in range(n):
        samples = SimulatedAdapter("blocking", seed=i, start_ts=100 + i).collect(0.3, 0.01)
        out.append(StallEvent(100 + i, 100.3 + i, 300.0, samples))
    return out


def test_ranks_blocking_function_first_and_explains():
    res = EvidenceGraph().analyze(_stalls(),
                                  requests=[{"ts": 100.0, "path": "/blocking", "latency_ms": 310}])
    top = res["suspects"][0]
    assert top["function"] in {"time.sleep", "workloads.blocking_sleep"}
    assert top["reasons"] and res["limitations"]
    assert "not causation" in res["limitations"][0].lower()
    assert any(s["function"] == "app.blocking" for s in res["suspects"])


def test_generic_frames_are_ignored():
    res = EvidenceGraph().analyze(_stalls())
    names = [s["function"] for s in res["suspects"]]
    assert "main" not in names and "uvicorn.run" not in names


def test_low_confidence_with_single_stall():
    res = EvidenceGraph().analyze(_stalls(1))
    assert res["suspects"][0]["confidence"] == "low"


def test_empty_input_is_safe():
    res = EvidenceGraph().analyze([])
    assert res["suspects"] == [] and res["stall_count"] == 0
