"""Compare old and optimized flamegraph tree construction on synthetic profiles.

Results describe only tree construction, not sampling or application throughput.
Run from repository root:
    python scripts/benchmark_flamegraph.py --out reports/flamegraph-benchmark.json
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import statistics
import sys
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analytics.flamegraph import folded_to_tree
from profiler.models import FoldedProfile


def reference_folded_to_tree(profile: FoldedProfile) -> dict:
    """Previous implementation: scan the existing sibling list for each frame."""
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


def make_profiles(size):
    return {
        "small": FoldedProfile({
            f"server;route_{i // 8};handler_{i % 8};work": i % 7 + 1
            for i in range(32)
        }),
        "mixed": FoldedProfile({
            f"server;worker_{i % 80};task_{i // 80};work": i % 7 + 1
            for i in range(size)
        }),
        "wide": FoldedProfile({
            f"server;handler_{i};work": i % 7 + 1
            for i in range(size)
        }),
    }


def measured_ms(fn, profile, iterations):
    start = perf_counter_ns()
    for _ in range(iterations):
        fn(profile)
    return (perf_counter_ns() - start) / iterations / 1_000_000


def benchmark_case(profile, repeats):
    reference = reference_folded_to_tree(profile)
    actual = folded_to_tree(profile)
    if actual != reference:
        raise RuntimeError("Tree mismatch; refusing to report a speedup.")
    # Batch tiny cases for more stable clock measurements.
    iterations = 100 if len(profile.stacks) <= 100 else 1
    before, after = [], []
    for i in range(repeats):
        ordered = (
            [(reference_folded_to_tree, before), (folded_to_tree, after)]
            if i % 2 == 0 else
            [(folded_to_tree, after), (reference_folded_to_tree, before)]
        )
        for fn, timings in ordered:
            timings.append(measured_ms(fn, profile, iterations))
    b, a = statistics.median(before), statistics.median(after)
    return {
        "unique_stacks": len(profile.stacks),
        "sample_weight_total": profile.total(),
        "tree_equal": True,
        "iterations_per_repeat": iterations,
        "reference_ms": before,
        "optimized_ms": after,
        "reference_median_ms": b,
        "optimized_median_ms": a,
        "reference_stdev_ms": statistics.stdev(before),
        "optimized_stdev_ms": statistics.stdev(after),
        "speedup_ratio": b / a if a else None,
        "time_reduction_pct": (1 - a / b) * 100 if b else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=7)
    parser.add_argument("--stacks", type=int, default=4000)
    parser.add_argument("--out", type=Path, default=Path("reports/flamegraph-benchmark.json"))
    args = parser.parse_args()
    if not 3 <= args.repeats <= 20 or not 100 <= args.stacks <= 20000:
        parser.error("Use 3–20 repeats and 100–20000 stacks.")
    results = {}
    print("Scenario        Stacks   Before ms    After ms   Speedup")
    for name, profile in make_profiles(args.stacks).items():
        row = benchmark_case(profile, args.repeats)
        results[name] = row
        print(f"{name:12} {row['unique_stacks']:9} {row['reference_median_ms']:11.3f}"
              f" {row['optimized_median_ms']:11.3f} {row['speedup_ratio']:8.2f}x", flush=True)
    report = {
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "system": platform.system(),
        "os_release": platform.release(),
        "python": platform.python_version(),
        "repeats": args.repeats,
        "mode": "Synthetic microbenchmark of flamegraph tree construction",
        "cases": results,
        "limitations": [
            "Identical input and equal output; no HTTP requests or actual profiler sampling timed.",
            "Wide fan-out specifically stresses sibling lookup; real profiles may be narrower.",
            "Temporary dictionary indexes increase construction-time memory; memory not measured.",
            "Timing varies by machine, Python version, scheduler, and allocation/GC effects.",
            "Do not interpret these values as overall profiler overhead or production throughput.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Output equality verified in all scenarios.")
    print("Saved:", args.out)


if __name__ == "__main__":
    main()
