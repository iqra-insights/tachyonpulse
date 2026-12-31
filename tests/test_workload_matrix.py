"""Deterministic tests of workload evidence aggregation (not timing tests)."""
from scripts.workload_matrix import overlaps, percentile, summarize_case


def request(ts, ms=100):
    return {"ts": ts, "latency_ms": ms}


def event(start, end):
    return {
        "start_ts": start, "end_ts": end, "duration_ms": (end - start) * 1000,
        "stacks": [{"frames": ["app", "workload"]}],
    }


def test_overlap_requires_positive_intersection():
    r = request(10, 1000)
    assert overlaps(r, event(10.5, 11.5))
    assert not overlaps(r, event(11, 12))
    assert not overlaps(r, event(9, 10))
    assert not overlaps(r, event(10.5, 10.5))


def test_percentile_interpolates_sorted_samples():
    assert percentile([40, 10, 30, 20], .5) == 25
    assert percentile([10, 20], .95) == 19.5
    assert percentile([7], .95) == 7
    assert percentile([], .95) is None


def test_repeated_overlap_deduplicates_one_stall():
    s = event(10.05, 10.15)
    result = summarize_case([request(10), request(10.08)], [s, s])
    assert result["requests"] == 2
    assert result["requests_overlapping_stalls"] == 2
    assert result["overlapping_stalls"] == 1
    assert result["total_overlapping_stall_ms"] == 100
    assert result["sampled_last_frames"] == ["workload"]


def test_unrelated_stall_is_excluded():
    result = summarize_case([request(10)], [event(20, 21)])
    assert result["requests_overlapping_stalls"] == 0
    assert result["overlapping_stalls"] == 0
    assert result["latency_mean_ms"] == 100
    assert result["sampled_last_frames"] == []


def test_empty_measurements_are_not_zero_latency():
    result = summarize_case([], [event(20, 21)])
    assert result["requests"] == 0
    assert result["latency_mean_ms"] is None
    assert result["latency_p95_ms"] is None
    assert result["overlapping_stalls"] == 0
    assert result["total_overlapping_stall_ms"] == 0
