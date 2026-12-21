"""Wrapper around Python 3.15's Tachyon sampling profiler (PEP 799 `profiling` package).

HONESTY NOTE: exact CLI flags (e.g. async-aware option) and Windows PID-attach permissions
MUST be verified on your machine with:  python -m profiling.sampling --help
This module never hard-codes flags: you pass the argument list you verified.
"""
import importlib.util
import subprocess
import sys


def is_available() -> bool:
    try:
        return importlib.util.find_spec("profiling.sampling") is not None
    except ModuleNotFoundError:
        return False


def help_text() -> str:
    if not is_available():
        return "profiling.sampling not available on this Python (" + sys.version.split()[0] + ")"
    r = subprocess.run([sys.executable, "-m", "profiling.sampling", "--help"],
                       capture_output=True, text=True, timeout=30)
    return r.stdout or r.stderr


def run_tachyon(args: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    """Run `python -m profiling.sampling <args>`; args come from the verified --help output."""
    if not is_available():
        raise RuntimeError("Tachyon not available; use SimulatedAdapter / InProcessSamplerAdapter")
    return subprocess.run([sys.executable, "-m", "profiling.sampling", *args],
                          capture_output=True, text=True, timeout=timeout)
