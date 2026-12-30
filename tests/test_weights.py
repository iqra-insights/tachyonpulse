import pytest
from forensics.evidence_graph import EvidenceGraph
from forensics.stall_detector import StallEvent
from profiler.models import StackSample


def _stall():
    s = [StackSample(1.0 + i * 0.01, ("main", "app.py:handler", "work.py:slow")) for i in range(10)]
    return [StallEvent(1.0, 1.1, 100.0, s)]


def test_default_weights_sum_to_one():
    assert sum(EvidenceGraph().w) == pytest.approx(1.0)


def test_custom_weights_change_scores():
    a = EvidenceGraph().analyze(_stall())["suspects"][0]["score"]
    b = EvidenceGraph(weights=(1, 0, 0, 0)).analyze(_stall())["suspects"][0]["score"]
    assert a != b


@pytest.mark.parametrize("bad", [(-1, 0, 0, 0), (0, 0, 0, 0), (1, 1, 1)])
def test_bad_weights_rejected(bad):
    with pytest.raises(ValueError):
        EvidenceGraph(weights=bad)


@pytest.mark.parametrize("bad", [(float("nan"), 1, 1, 1), (float("inf"), 0, 0, 0)])
def test_non_finite_weights_rejected(bad):
    with pytest.raises(ValueError):
        EvidenceGraph(weights=bad)


def test_empty_stalls_are_zero():
    result = EvidenceGraph().analyze([])
    assert result["total_stalled_ms"] == 0
    assert result["suspects"] == []
