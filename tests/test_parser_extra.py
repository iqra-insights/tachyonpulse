
from profiler.stack_parser import parse_folded, function_stats


def test_duplicate_stack_entries_are_combined():
    data = """
    main;process 10
    main;process 20
    """
    result = parse_folded(data)
    assert result.stacks["main;process"] == 30


def test_blank_lines_and_comments_are_ignored():
    data = """
    # sample comment

    main;process 10

    """
    result = parse_folded(data)
    assert result.stacks["main;process"] == 10


def test_malformed_lines_are_skipped():
    data = """
    main;process 10
    invalid line
    another;process abc
    """
    result = parse_folded(data)
    assert result.stacks["main;process"] == 10
    assert len(result.stacks) == 1


def test_function_stats_returns_expected_data():
    data = """
    main;process 10
    main;process 20
    """
    result = parse_folded(data)
    stats = function_stats(result)

    assert stats["process"]["self"] == 30
    assert stats["process"]["total"] == 30
    assert stats["main"]["total"] == 30
