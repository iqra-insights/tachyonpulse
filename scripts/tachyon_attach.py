"""Week-1 deliverable: CLI wrapper around Python 3.15's Tachyon sampling profiler.

UNTESTED by the author (written on Python 3.12). Use ONLY flags you saw in:
    python -m profiling.sampling --help
Examples (adapt to what --help really shows):
    python scripts/tachyon_attach.py --check
    python scripts/tachyon_attach.py --out sample_data -- <verified tachyon args e.g. attach flags + PID>
Output is saved to sample_data/ so the parser can be developed against REAL output.
Safety: local use only; never expose this as a network endpoint.
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from profiler import tachyon_adapter as t  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--check", action="store_true", help="only report availability + --help text")
ap.add_argument("--out", default="sample_data")
ap.add_argument("tachyon_args", nargs="*", help="arguments after '--' go to profiling.sampling")
a = ap.parse_args()

if a.check or not a.tachyon_args:
    print("Tachyon available:", t.is_available())
    print(t.help_text())
    sys.exit(0 if t.is_available() else 2)

res = t.run_tachyon(a.tachyon_args)
Path(a.out).mkdir(exist_ok=True)
f = Path(a.out) / f"tachyon_raw_{int(time.time())}.txt"
f.write_text(f"# args: {a.tachyon_args}\n# returncode: {res.returncode}\n{res.stdout}\n--- stderr ---\n{res.stderr}")
print("returncode:", res.returncode, "| saved:", f)
