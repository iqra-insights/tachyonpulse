"""Modules 6+7: differential profile + regression detection."""
from profiler.models import FoldedProfile
from profiler.stack_parser import function_stats


def diff_profiles(before: FoldedProfile, after: FoldedProfile, min_delta: float = 0.02) -> list[dict]:
    """Compare SELF-time share per function (normalised, so different sample totals are fair).
    Returns functions sorted by increase in share; `regressed` if delta >= min_delta."""
    b, a = function_stats(before), function_stats(after)
    tb, ta = before.total() or 1, after.total() or 1
    rows = []
    for fn in set(b) | set(a):
        sb, sa = b.get(fn, {"self": 0})["self"] / tb, a.get(fn, {"self": 0})["self"] / ta
        rows.append({"function": fn, "before_share": round(sb, 4), "after_share": round(sa, 4),
                     "delta": round(sa - sb, 4), "regressed": (sa - sb) >= min_delta})
    rows.sort(key=lambda r: r["delta"], reverse=True)
    return rows


def differential_folded(before: FoldedProfile, after: FoldedProfile) -> str:
    """Folded lines 'stack before after' (input style for differential flamegraph tools)."""
    keys = set(before.stacks) | set(after.stacks)
    return "\n".join(f"{k} {before.stacks.get(k, 0)} {after.stacks.get(k, 0)}" for k in sorted(keys))


def compare_latency(before: dict, after: dict, tolerance_pct: float = 10.0) -> dict:
    res = {}
    for key in ("mean_ms", "p50_ms", "p95_ms", "p99_ms"):
        if key in before and key in after and before[key] > 0:
            pct = (after[key] - before[key]) / before[key] * 100
            res[key] = {"before": round(before[key], 2), "after": round(after[key], 2),
                        "change_pct": round(pct, 1), "regressed": pct > tolerance_pct}
    return res
