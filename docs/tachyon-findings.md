# Tachyon availability

Reported Windows checks from Iqra's supplied terminal/history (Python 3.13.9, Windows 10.0.26300):
- Python launcher `py` was unavailable.
- `python -m profiling.sampling --help` raised `ModuleNotFoundError: No module named 'profiling'`.
- `sys._is_gil_enabled()` returned True (standard GIL-enabled build).

The assignment's Tachyon target uses Python 3.15. External PID attach has not been verified. The in-process heartbeat/watchdog detector is the working fallback. It requires instrumentation at startup and does not meet a zero-code-change external attachment requirement. Confirm fallback acceptance with the mentor.

Recheck on Windows:

    python --version
    py -0p
    python -m profiling.sampling --help
    python -c "import sys; print(getattr(sys, '_is_gil_enabled', lambda: 'unavailable')())"

Do not install an unofficial Python/profiler binary. Record the actual output and confirm requirements with the mentor.
