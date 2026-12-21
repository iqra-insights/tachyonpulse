"""Module 2b: parse / write folded stacks and compute simple function stats."""
from collections import Counter
from profiler.models import FoldedProfile


def parse_folded(text: str) -> FoldedProfile:
    """Parse lines like 'main;handler;json.loads 42'. Bad lines are skipped, not fatal."""
    prof = FoldedProfile()
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        stack, _, count = line.rpartition(" ")
        if not stack or not count.isdigit():
            continue
        prof.stacks[stack] = prof.stacks.get(stack, 0) + int(count)
    return prof


def to_folded(profile: FoldedProfile) -> str:
    return "\n".join(f"{s} {c}" for s, c in sorted(profile.stacks.items()))


def function_stats(profile: FoldedProfile) -> dict[str, dict[str, int]]:
    """self = samples where function is the leaf; total = samples where it appears anywhere."""
    self_c, total_c = Counter(), Counter()
    for stack, count in profile.stacks.items():
        frames = stack.split(";")
        self_c[frames[-1]] += count
        for fn in set(frames):
            total_c[fn] += count
    return {fn: {"self": self_c[fn], "total": total_c[fn]} for fn in total_c}
