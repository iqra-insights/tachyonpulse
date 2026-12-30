"""Module 12a: repeatable load generator.  python -m analytics.benchmark --url http://127.0.0.1:8000/normal -n 500 -c 20"""
import argparse
import asyncio
import json
import time
from urllib.parse import urlsplit
import httpx
from analytics.latency import summarize


async def run_load(url: str, n: int = 500, concurrency: int = 20, warmup: int = 20) -> dict:
    sem = asyncio.Semaphore(concurrency)
    lat: list[float] = []
    errors = 0
    async with httpx.AsyncClient(timeout=30, trust_env=urlsplit(url).hostname not in {"127.0.0.1", "localhost", "::1"}) as client:
        for _ in range(warmup):
            await client.get(url)

        async def one():
            nonlocal errors
            async with sem:
                t = time.perf_counter()
                try:
                    r = await client.get(url)
                    r.raise_for_status()
                    lat.append((time.perf_counter() - t) * 1000)
                except Exception:
                    errors += 1

        start = time.perf_counter()
        await asyncio.gather(*(one() for _ in range(n)))
        dur = time.perf_counter() - start
    out = summarize(lat, dur)
    out.update({"errors": errors, "concurrency": concurrency, "url": url})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8000/normal")
    ap.add_argument("-n", type=int, default=500)
    ap.add_argument("-c", type=int, default=20)
    a = ap.parse_args()
    print(json.dumps(asyncio.run(run_load(a.url, a.n, a.c)), indent=2))
