"""Module 8: latency analytics."""
import numpy as np


def summarize(latencies_ms: list[float], duration_s: float | None = None) -> dict:
    if not latencies_ms:
        return {"count": 0}
    a = np.asarray(latencies_ms, dtype=float)
    out = {"count": int(a.size), "mean_ms": float(a.mean()),
           "p50_ms": float(np.percentile(a, 50)), "p95_ms": float(np.percentile(a, 95)),
           "p99_ms": float(np.percentile(a, 99)), "min_ms": float(a.min()), "max_ms": float(a.max())}
    if duration_s:
        out["throughput_rps"] = a.size / duration_s
    return out
