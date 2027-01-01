# Flamegraph tree-construction optimization

## Problem and implementation

The existing builder searched a list of sibling nodes for every visited stack
frame. For a parent with many distinct child frames, the cumulative cost of
those linear scans can grow quadratically with sibling count.

The updated builder keeps a temporary dictionary per parent, mapping frame
names to an existing child and that child's index. Average-case lookup is
constant time rather than scanning every sibling. If F is the number of
frame visits across all unique folded stacks, expected construction time is
O(F), excluding string splitting/hash costs. Temporary index space is O(N)
for N distinct tree nodes. The response still uses ordinary JSON dictionaries
and child lists. Sample weights, root totals, first-seen sibling order and
the API output schema are preserved.

## Repeatable comparison

Run from the repository root:

```cmd
python scripts\benchmark_flamegraph.py --repeats 7 --stacks 4000 --out docs\results\flamegraph-benchmark-windows.json
python -m pytest -q
```

The benchmark contains the previous linear-scan algorithm as a reference.
Three deterministic synthetic profiles cover a small tree (32 stacks), a
mixed-fan-out tree (4,000 stacks by default) and a very wide sibling tree
(4,000 stacks by default). Both implementations receive identical weighted
inputs; tree equality is checked before timing. The benchmark alternates
execution order across repeats, captures individual timings, medians, standard
deviations, speedup ratios and percentage time reductions. Small cases use
100 constructions per repeat to reduce timer noise.

The six regression tests cover empty profiles, weighted prefixes, same-named
frames under distinct parents, insertion order, JSON serialization, unchanged
inputs, randomized tree equality and benchmark case equality.

## Interpretation and limits

The measured Linux reference is separate from a Windows run. The wide case
intentionally exposes the old algorithm's worst scaling; do not generalize
its speedup to every profile. Small inputs may show little benefit or even
regression. The additional indexes consume temporary memory, which this
benchmark does not measure. This measures construction only, not full
dashboard response time, real application throughput, monitoring overhead,
or external Tachyon attachment. The previous mixed HTTP workload experiment
is separate and its numeric results must not be compared directly with these
microbenchmark timings.
