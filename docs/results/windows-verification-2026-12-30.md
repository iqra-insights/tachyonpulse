# Windows verification — 30 December 2026

Source: Iqra's Windows CMD output, supplied directly in the conversation. Python 3.13.9, Windows-11-10.0.26300-SP0. The initial upgraded package ran **55 passed, 1 deprecation warning in 9.27s** on the laptop. The subsequent console upgrade has its own tests; rerun on Windows.

## Detection proof
Five 50 ms blockers injected. Six duration-matching events: 46.72, 49.54, 50.98, 48.42, 51.07, 50.49 ms. Four sampled top frames were workloads.py:blocking_sleep; the other two were inspect.py:getsourcefile and windows_events.py:send. This demonstrates in-process detection of delayed heartbeats, not perfect accuracy or external PID attachment.

## Live proof
Six real stalls and six request records ingested, zero added when repeating the batch; top suspect workloads.py:blocking_sleep. Stall table, flame graph, report, idempotence and HTML route passed in the local proof (temporary database).

## EvidenceGraph simulated sensitivity experiment
Three sets of weights tested for blocking, CPU, and JSON scenarios. The top function remained time.sleep, workloads.cpu_burn and json.loads respectively; score magnitudes changed. These are heuristic associations on simulated data, not validation of causal weights.

## Overhead benchmark
Five OFF/ON pairs, 1,000 requests/run, concurrency 20. Mean throughput OFF 107.32298703781007 rps; ON 102.93179459892794 rps. Population standard deviations 3.866382798245609 and 4.134619210256727 rps respectively. Observed throughput degradation 4.091567482495717%. Mean difference (4.39 rps) comparable to observed spread; the <2% point-estimate target was not met. This measures the in-process detector, not external Tachyon attach. The user's CMD confirmed the original raw artifact was copied to docs/results/overhead-windows.json.
