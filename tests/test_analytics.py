from analytics.latency import summarize
from analytics.regression import diff_profiles, compare_latency, differential_folded
from profiler.stack_parser import parse_folded


def test_summarize_percentiles():
    s = summarize([float(i) for i in range(1, 101)], duration_s=2)
    assert s["count"] == 100 and abs(s["p50_ms"] - 50.5) < 0.01
    assert s["p99_ms"] > s["p95_ms"] > s["p50_ms"] and s["throughput_rps"] == 50


def test_summarize_empty():
    assert summarize([]) == {"count": 0}


def test_diff_flags_regressed_function():
    before = parse_folded("main;a 90\nmain;b 10")
    after = parse_folded("main;a 50\nmain;b 10\nmain;c 40")
    rows = diff_profiles(before, after)
    assert rows[0]["function"] == "c" and rows[0]["regressed"] is True
    assert "main;c 0 40" in differential_folded(before, after)


def test_compare_latency_regression():
    r = compare_latency({"p95_ms": 10, "mean_ms": 5}, {"p95_ms": 15, "mean_ms": 5.1})
    assert r["p95_ms"]["regressed"] and not r["mean_ms"]["regressed"]
