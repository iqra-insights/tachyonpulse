from profiler.stack_parser import parse_folded, to_folded, function_stats

SAMPLE = "main;handler;json.loads 30\nmain;handler;db.query 10\n# comment\nbad line here\nmain;idle 60\n"


def test_parse_skips_bad_lines_and_counts():
    p = parse_folded(SAMPLE)
    assert p.total() == 100
    assert p.stacks["main;handler;json.loads"] == 30


def test_roundtrip():
    p = parse_folded(SAMPLE)
    assert parse_folded(to_folded(p)).stacks == p.stacks


def test_function_stats_self_vs_total():
    s = function_stats(parse_folded(SAMPLE))
    assert s["handler"]["total"] == 40 and s["handler"]["self"] == 0
    assert s["json.loads"]["self"] == 30
