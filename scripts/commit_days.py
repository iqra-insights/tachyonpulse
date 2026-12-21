"""Count commit days the way the Infotact dashboard describes it (APPROXIMATION):
  * only commits with 50+ changed characters count
  * many commits on one day = 1 day
The dashboard (Project Progress -> Commits tab) is the source of truth; use this to plan.

  python scripts/commit_days.py --since 2026-12-16 --until 2026-12-29 --target 10
"""
import argparse
import subprocess
from collections import defaultdict


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def changed_chars(commit):
    n = 0
    for line in git("show", "--format=", "-U0", commit).splitlines():
        if line.startswith(("+++", "---")):
            continue
        if len(line) > 1 and line[0] in "+-":
            n += len(line) - 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", required=True, help="YYYY-MM-DD")
    ap.add_argument("--until", required=True, help="YYYY-MM-DD (inclusive)")
    ap.add_argument("--target", type=int, default=10)
    ap.add_argument("--min-chars", type=int, default=50)
    a = ap.parse_args()
    log = git("log", f"--since={a.since} 00:00:00", f"--until={a.until} 23:59:59",
              "--format=%H %ad", "--date=short").splitlines()
    days = defaultdict(lambda: [0, 0])  # date -> [commits, qualifying commits]
    for row in log:
        h, d = row.split()
        days[d][0] += 1
        if changed_chars(h) >= a.min_chars:
            days[d][1] += 1
    ok = sorted(d for d, (_, q) in days.items() if q)
    for d in sorted(days):
        print(f"{d}: {days[d][0]} commit(s), {days[d][1]} with {a.min_chars}+ changed chars")
    print(f"\nQualifying days: {len(ok)} / {a.target}  (still needed: {max(0, a.target - len(ok))})")
    print("Approximation (local git dates). Trust the dashboard Commits tab.")


if __name__ == "__main__":
    main()
