"""Check compatibility and aggregation of indexed flamegraph construction."""
import json
import random

from analytics.flamegraph import folded_to_tree
from profiler.models import FoldedProfile
from scripts.benchmark_flamegraph import reference_folded_to_tree, make_profiles


def test_empty_profile():
    assert folded_to_tree(FoldedProfile()) == {"name": "root", "value": 0, "children": []}


def test_prefix_and_leaf_weights():
    result = folded_to_tree(FoldedProfile({"a": 3, "a;b": 5, "a;c": 2, "d": 4}))
    assert result["value"] == 14
    assert result["children"] == [
        {"name": "a", "value": 10, "children": [
            {"name": "b", "value": 5, "children": []},
            {"name": "c", "value": 2, "children": []},
        ]},
        {"name": "d", "value": 4, "children": []},
    ]


def test_same_frame_under_different_parents():
    result = folded_to_tree(FoldedProfile({"a;work": 2, "b;work": 7}))
    assert [n["children"][0]["value"] for n in result["children"]] == [2, 7]


def test_first_seen_order_and_public_schema():
    profile = FoldedProfile({"z;x": 1, "a;z": 2, "z;b": 3})
    result = folded_to_tree(profile)
    assert [n["name"] for n in result["children"]] == ["z", "a"]
    assert [n["name"] for n in result["children"][0]["children"]] == ["x", "b"]
    assert json.loads(json.dumps(result)) == reference_folded_to_tree(profile)


def test_deterministic_random_profiles_match_reference():
    rng = random.Random(101)
    for _ in range(20):
        profile = FoldedProfile({
            ";".join(rng.choice(("a", "b", "c", "root", "")) for _ in range(rng.randint(1, 7))):
            rng.randint(0, 20) for _ in range(100)
        })
        before = profile.stacks.copy()
        assert folded_to_tree(profile) == reference_folded_to_tree(profile)
        assert profile.stacks == before


def test_benchmark_profiles_match_reference():
    for profile in make_profiles(200).values():
        assert folded_to_tree(profile) == reference_folded_to_tree(profile)
