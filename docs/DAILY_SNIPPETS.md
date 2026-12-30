> Historical starter material. The current upgrade, dates, and verification are in README.md, docs/WINDOWS_START_HERE.md and docs/DAILY_PLAN.md. Do not rely on older planned dates or test counts.

# Daily code snippets (all TESTED together in a scratch copy: 49 tests pass, `tsc -b` + `npm run build` pass)
Use each one ON ITS DAY (see DAILY_PLAN.md). Type or paste it yourself, run the tests, then READ it until you can explain every line
(viva). Ask your mentor whether AI-written starter code must be disclosed; the assignment letter requires original work.

## Day 3: tests/test_parser_extra.py (new file)
```python
from profiler.stack_parser import parse_folded, to_folded, function_stats


def test_duplicate_stacks_are_summed():
    assert parse_folded("a;b 2\na;b 3").stacks == {"a;b": 5}


def test_comments_blank_lines_and_spaces_are_ignored():
    assert parse_folded("# note\n\n  a;b 1  \n").stacks == {"a;b": 1}


def test_malformed_lines_are_skipped_not_fatal():
    assert parse_folded("onetoken\nx;y notanumber\n 5\nok 2").stacks == {"ok": 2}


def test_roundtrip_and_function_stats():
    p = parse_folded("a;b 3\na;c 1")
    assert parse_folded(to_folded(p)).stacks == p.stacks
    s = function_stats(p)
    assert s["a"] == {"self": 0, "total": 4} and s["b"] == {"self": 3, "total": 3}
```

## Day 6: dashboard bug, the HTML report link ignores the "live" source
In `frontend/react-app/src/App.tsx` change
`<a href="/api/demo/report" target="_blank" rel="noreferrer">` to
`<a href={scenario === 'live' ? '/api/live/report' : '/api/demo/report'} target="_blank" rel="noreferrer">`
then `cd frontend\react-app ; npm run build`. Commit: `fix(frontend): live source opens the live report`.

## Day 7: EvidenceGraph ignores framework frames
Real run showed `routing.py:handle` and `_tasks.py:_run_coro` ranked as suspects (they are victims). In `forensics/evidence_graph.py` extend DEFAULT_IGNORE:
```python
DEFAULT_IGNORE = ("main", "uvicorn", "asyncio", "<module>", "run_forever", "_run_once",
                  "run_until_complete", "select", "threading.py", "runners.py", "base_events.py",
                  "routing.py", "_tasks.py", "applications.py")
```
(keep any items your file already has; just add the last three). New file `tests/test_framework_frames.py`:
```python
from forensics.evidence_graph import EvidenceGraph
from forensics.stall_detector import StallEvent
from profiler.models import StackSample


def test_framework_frames_are_not_suspects():
    frames = ("main", "routing.py:handle", "_tasks.py:_run_coro", "workloads.py:blocking_sleep")
    samples = [StackSample(1.0 + i * 0.01, frames) for i in range(10)]
    res = EvidenceGraph().analyze([StallEvent(1.0, 1.1, 100.0, samples)])
    names = [x["function"] for x in res["suspects"]]
    assert names[0] == "workloads.py:blocking_sleep"
    assert "routing.py:handle" not in names and "_tasks.py:_run_coro" not in names
```

## Day 8: configurable weights
Replace `__init__` in `forensics/evidence_graph.py`:
```python
    def __init__(self, ignore=DEFAULT_IGNORE, slow_request_ms: float = 20.0,
                 weights=(0.40, 0.25, 0.20, 0.15)):
        """weights = (self_share, consistency, contrast, request_overlap); normalised to sum to 1."""
        if len(weights) != 4 or any(w < 0 for w in weights) or sum(weights) == 0:
            raise ValueError("weights must be 4 non-negative numbers, not all zero")
        total = sum(weights)
        self.w = tuple(w / total for w in weights)
        self.ignore, self.slow_request_ms = ignore, slow_request_ms
```
and replace the line `score = 0.40 * self_share + ...` with
```python
            score = (self.w[0] * self_share + self.w[1] * consistency
                     + self.w[2] * contrast + self.w[3] * req_ratio)
```
New file `tests/test_weights.py`:
```python
import pytest
from forensics.evidence_graph import EvidenceGraph
from forensics.stall_detector import StallEvent
from profiler.models import StackSample


def _stall():
    s = [StackSample(1.0 + i * 0.01, ("main", "app.py:handler", "work.py:slow")) for i in range(10)]
    return [StallEvent(1.0, 1.1, 100.0, s)]


def test_default_weights_sum_to_one():
    assert sum(EvidenceGraph().w) == pytest.approx(1.0)


def test_custom_weights_change_scores():
    a = EvidenceGraph().analyze(_stall())["suspects"][0]["score"]
    b = EvidenceGraph(weights=(1, 0, 0, 0)).analyze(_stall())["suspects"][0]["score"]
    assert a != b


@pytest.mark.parametrize("bad", [(-1, 0, 0, 0), (0, 0, 0, 0), (1, 1, 1)])
def test_bad_weights_rejected(bad):
    with pytest.raises(ValueError):
        EvidenceGraph(weights=bad)
```
Day 9 experiment idea: run `EvidenceGraph(weights=...)` with 3 weight sets on the same ingested stalls and record how the ranking changes in docs/evidencegraph-experiments.md.

## Day 14: live stalls table (backend + frontend)
Backend, add to `backend/main.py` (next to the other /api/live routes):
```python
@app.get("/api/live/stalls")
def live_stalls():
    stalls, _ = _live()
    return [{"start_ts": s.start_ts, "duration_ms": s.duration_ms, "samples": len(s.stacks),
             "top_frame": s.stacks[-1].frames[-1] if s.stacks else None} for s in stalls][-100:]
```
Test `tests/test_live_stalls.py`:
```python
from tests.test_ingest import _real_payload, client  # noqa: F401  (reuses the fixture)


def test_live_stalls_table_data(client):  # noqa: F811
    client.post("/api/ingest", json=_real_payload(3))
    rows = client.get("/api/live/stalls").json()
    assert len(rows) >= 3 and all(r["duration_ms"] >= 60 for r in rows)
    assert "blocking_call_in_async_code" in rows[0]["top_frame"]
```
Frontend: in `src/types.ts` add
```ts
export interface StallRow { start_ts: number; duration_ms: number; samples: number; top_frame: string | null }
```
in `src/api.ts` add `StallRow` to the `import type { ... }` line, and at the end add
```ts
export const getLiveStalls = () => j<StallRow[]>('/api/live/stalls')
```
in `src/App.tsx`: add `StallRow` to the type import; add state `const [stalls, setStalls] = useState<StallRow[]>([])`;
add an effect after `useEffect(() => { void load() }, [load])`:
```tsx
  useEffect(() => {
    if (scenario === 'live') api.getLiveStalls().then(setStalls).catch((e) => setError(String(e)))
    else setStalls([])
  }, [scenario])
```
and above `<h3>Snapshots and comparison</h3>` add
```tsx
      {stalls.length > 0 && (
        <>
          <h3>Detected stalls (live)</h3>
          <table><thead><tr><th>Duration (ms)</th><th>Samples</th><th>Top frame</th></tr></thead>
            <tbody>{stalls.slice(-10).reverse().map((s) => (
              <tr key={s.start_ts}><td>{s.duration_ms.toFixed(1)}</td><td>{s.samples}</td><td>{s.top_frame}</td></tr>))}</tbody></table>
        </>
      )}
```
Run `npx tsc -b` and `npm run build` inside frontend\react-app.

## Day 15: hung-process snapshot API (safe, lists files only)
`forensics/hung_snapshot.py` already writes snapshots; this exposes them read-only. In `backend/main.py` add `import json` and `import re` at the top, then:
```python
# ...add near the other imports/constants in backend/main.py:
_SAFE_NAME = re.compile(r"^[A-Za-z0-9_.-]+\.json$")


def _hung_dir() -> Path:
    return Path(os.getenv("TP_HUNG_DIR", str(ROOT / "reports" / "hung")))


@app.get("/api/hung")
def hung_list():
    d = _hung_dir()
    if not d.exists():
        return []
    out = []
    for p in sorted(d.glob("*.json"), reverse=True)[:50]:
        try:
            j = json.loads(p.read_text())
            out.append({"name": p.name, "ts": j.get("ts"), "reason": j.get("reason"),
                        "threads": len(j.get("threads", []))})
        except (ValueError, OSError):
            continue
    return out


@app.get("/api/hung/{name}")
def hung_get(name: str):
    if not _SAFE_NAME.match(name):          # blocks path traversal like ../secret.json
        raise HTTPException(400, "bad snapshot name")
    p = _hung_dir() / name
    if not p.is_file():
        raise HTTPException(404, "snapshot not found")
    return json.loads(p.read_text())
```
Test `tests/test_hung_api.py`:
```python
from fastapi.testclient import TestClient
from backend.main import app
from forensics.hung_snapshot import write_snapshot


def test_hung_snapshots_list_get_and_traversal(tmp_path, monkeypatch):
    monkeypatch.setenv("TP_HUNG_DIR", str(tmp_path))
    write_snapshot(tmp_path / "a.json", "health check failed 3 times")
    c = TestClient(app)
    rows = c.get("/api/hung").json()
    assert rows[0]["name"] == "a.json" and rows[0]["threads"] >= 1
    assert c.get("/api/hung/a.json").json()["reason"] == "health check failed 3 times"
    assert c.get("/api/hung/evil.txt").status_code == 400
    assert c.get("/api/hung/..%2Fa.json").status_code in (400, 404)
    assert c.get("/api/hung/missing.json").status_code == 404
```
Design note for viva: the endpoint never dumps the live server's own threads (that would leak internals); it only reads snapshot files and rejects any name that is not `[A-Za-z0-9_.-]+.json` (path traversal).
