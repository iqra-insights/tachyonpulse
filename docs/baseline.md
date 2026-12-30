# Monitor overhead benchmark

## Reference measurement (30 Dec 2026)

Environment: AI-assisted Linux sandbox, Python 3.12.16, Linux 6.18.64 x86_64. Shared virtual resources; hardware/load not controlled. Not Iqra's Windows laptop.
Method: five interleaved off/on pairs, 1,000 measured `/normal` requests per run, concurrency 20, 20 warm-up requests before each run. No reported HTTP errors in any run.

| Metric | Monitor OFF | Monitor ON |
|---|---:|---:|
| Mean throughput, requests/sec | 223.57 | 207.58 |
| Population standard deviation, requests/sec | 16.73 | 46.48 |

Observed relative throughput degradation: **7.16%**. Difference of 16.00 requests/sec is smaller than the run-to-run standard deviation in both groups. Within observed variation; inconclusive about a stable slowdown. The observed point estimate does not meet the <2% target. No claim of statistical equivalence, no external Tachyon overhead measurement.

Raw measurements and exact platform/version: [overhead-linux.json](results/overhead-linux.json).
Run locally:

    python scripts\overhead_compare.py --repeats 5 -n 1000 -c 20

Then record the Windows output, mean, spread and errors separately before presenting or submitting.

## Windows measurement (30 Dec 2026)

Python 3.13.9, Windows-11-10.0.26300-SP0. Five OFF/ON pairs, 1,000 requests/run, concurrency 20. Mean OFF 107.32 rps (population SD 3.87); ON 102.93 rps (population SD 4.13). Observed degradation **4.09%**, point-estimate target not met; mean difference similar to run-to-run spread. User confirmed copying the raw benchmark to `docs/results/overhead-windows.json`. See [Windows verification](results/windows-verification-2026-12-30.md). The console reads the original saved artifact; it does not replace it.
