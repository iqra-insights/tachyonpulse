# EvidenceGraph weight sensitivity experiment

30 Dec 2026, AI-assisted reference run on deterministic demo data. Run `python scripts/weights_experiment.py` to reproduce.

| Set | Self share | Consistency | Contrast | Request overlap |
|---|---:|---:|---:|---:|
| Default | .40 | .25 | .20 | .15 |
| Self-share only | 1 | 0 | 0 | 0 |
| Contrast and requests | .10 | .10 | .40 | .40 |

| Scenario | Default top candidates | Self-share only | Contrast and requests |
|---|---|---|---|
| Blocking | time.sleep .710; app.blocking .403; workloads.blocking_sleep .403 | time.sleep .767; app.blocking 0; workloads.blocking_sleep 0 | time.sleep .483; app.blocking .407; workloads.blocking_sleep .407 |
| CPU | workloads.cpu_burn .710; app.cpu .403 | workloads.cpu_burn .767; app.cpu 0 | workloads.cpu_burn .483; app.cpu .407 |
| JSON | json.loads .710; app.json_blocker .403; workloads.parse_big_json_like .403 | json.loads .767; app.json_blocker 0; workloads.parse_big_json_like 0 | json.loads .483; app.json_blocker .407; workloads.parse_big_json_like .407 |

The top function remains the same for these three synthetic workloads; relative scores change strongly. Self-share alone assigns zero to ancestors that never appear as the leaf. Ties are sorted by function name. The demo gives no request log or normal-period baseline, so request overlap contributes zero and contrast is effectively presence above an empty baseline. This experiment does NOT validate causal ranking or weight calibration.

See [complete output](results/weights-experiment.txt). Extend personally by adding actual request evidence or a normal baseline and describing how rankings change.
