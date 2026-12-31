# Controlled workload comparison

The workload matrix exercises the actual monitored FastAPI simulator in a
fresh localhost process. It compares an ordinary asynchronous request, a
deliberate 80 ms synchronous sleep, CPU work (1.5 million iterations), the
same CPU work in a worker thread, and JSON processing (60,000 items).
Each case runs four sequential HTTP requests by default at a 20 ms
stall-detector threshold. It records server-side request latencies
(mean, p50, p95), detected stalls, overlap counts, and sampled last frames.

## Reproduce

From the repository root, with the project virtual environment activated:

```cmd
python scripts\workload_matrix.py --repeats 4 --out docs\results\workload-matrix-windows.json
python -m pytest -q
```

The report is generated from the detector and request log, never from
hard-coded expected values. To populate the live dashboard, first start
the backend at localhost:9000, then add `--ingest` to the matrix command.
By default the experiment does not modify the backend database.

The scripts start only a separate temporary simulator and stop it at the
end. No external process is attached. The generated JSON identifies the
operating system, Python version, threshold, repeat count and measurement
time. The Linux reference is a separate development-environment run.

## Interpret the measurements

Compare the blocking case with normal async waits. CPU and JSON workloads
may or may not stall above the threshold on a particular machine. A
threaded route can still experience scheduler and GIL effects; absence
of detected stalls is not proof of zero overhead. The small sample p95
is descriptive, not a production service-level guarantee. Wall-clock
request/stall overlap is evidence of association, not causation.
Stall durations in each case are complete durations of overlapping
events; they are not the exact sum of intersection durations. If a stall
overlaps more than one case, case counts and durations can double-count it.
The detector and request log are bounded; this small run is not a stress test.

The five deterministic tests cover overlap boundaries, interpolation,
deduplication, unrelated events and empty samples. The script itself
provides the real runtime experiment. This validates the in-process
workflow only; it does not demonstrate Tachyon external PID attach,
rank calibration, or a production overhead target.
