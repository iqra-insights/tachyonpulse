"""Module 6a: folded stacks -> d3-flame-graph tree JSON."""
from profiler.models import FoldedProfile, StackSample


def samples_to_folded(samples: list[StackSample]) -> FoldedProfile:
    prof = FoldedProfile()
    for s in samples:
        key = ";".join(s.frames)
        prof.stacks[key] = prof.stacks.get(key, 0) + s.weight
    return prof


def folded_to_tree(profile: FoldedProfile) -> dict:
    root = {"name": "root", "value": 0, "children": []}
    for stack, count in profile.stacks.items():
        root["value"] += count
        node = root
        for frame in stack.split(";"):
            child = next((c for c in node["children"] if c["name"] == frame), None)
            if child is None:
                child = {"name": frame, "value": 0, "children": []}
                node["children"].append(child)
            child["value"] += count
            node = child
    return root
