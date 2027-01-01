"""Module 6a: folded stacks -> d3-flame-graph tree JSON."""
from profiler.models import FoldedProfile, StackSample


def samples_to_folded(samples: list[StackSample]) -> FoldedProfile:
    prof = FoldedProfile()
    for s in samples:
        key = ";".join(s.frames)
        prof.stacks[key] = prof.stacks.get(key, 0) + s.weight
    return prof


def folded_to_tree(profile: FoldedProfile) -> dict:
    """Build the same ordered tree using per-parent dictionary lookups.

    The temporary index is separate from the public JSON tree, so it is
    never serialized. Sibling order remains first-seen order.
    """
    root = {"name": "root", "value": 0, "children": []}
    root_index = {}
    for stack, count in profile.stacks.items():
        root["value"] += count
        node, index = root, root_index
        for frame in stack.split(";"):
            entry = index.get(frame)
            if entry is None:
                child = {"name": frame, "value": 0, "children": []}
                node["children"].append(child)
                entry = (child, {})
                index[frame] = entry
            node, index = entry
            node["value"] += count
    return root
