# Overhead benchmark (my machine)
Date: [date]  Python: [version]  OS: [version]  CPU/RAM: [e.g. 4 cores, 8 GB]
Command: `python scripts\overhead_compare.py --repeats 5 -n 1000 -c 20`
(Output is also saved in reports/overhead.json)

| Item | Detector OFF | Detector ON |
|---|---|---|
| Mean throughput (req/s) | [x] | [x] |
| Std deviation | [x] | [x] |

Throughput change: [x]%   Target in mentor's plan: under 2%   Met? [yes / no / inconclusive]
Run-to-run noise (stdev) compared with the change: [your honest reading]
Limits: this measures only the in-process detector, not the external Tachyon sampler.
