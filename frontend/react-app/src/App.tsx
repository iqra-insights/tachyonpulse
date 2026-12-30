import { useCallback, useEffect, useState } from 'react'
import Flame from './Flame'
import * as api from './api'
import type { DiffRow, Evidence, FlameNode, SnapshotRow, StallRow } from './types'
import './App.css'

const SCENARIOS = ['blocking', 'cpu', 'json', 'normal', 'live']

export default function App() {
  const [scenario, setScenario] = useState('blocking')
  const [stalls, setStalls] = useState<StallRow[]>([])
  const [tree, setTree] = useState<FlameNode | null>(null)
  const [evidence, setEvidence] = useState<Evidence | null>(null)
  const [search, setSearch] = useState('')
  const [live, setLive] = useState(false)
  const [state, setState] = useState('idle')
  const [error, setError] = useState('')
  const [snaps, setSnaps] = useState<SnapshotRow[]>([])
  const [diff, setDiff] = useState<DiffRow[]>([])
  const [pick, setPick] = useState<{ a?: number; b?: number }>({})

  const load = useCallback(async () => {
    try {
      setError('')
      const [t, e] = await Promise.all([api.getFlame(scenario), api.getEvidence(scenario)])
      setTree(t); setEvidence(e)
      setStalls(scenario === "live" ? await api.getLiveStalls() : [])
    } catch (err) { setError(String(err)) }
  }, [scenario])

  useEffect(() => { void load() }, [load])
  useEffect(() => { api.listSnapshots().then(setSnaps).catch((e) => setError(String(e))) }, [])

  useEffect(() => {
    if (!live) return
    return api.openStream(scenario, (t) => setTree(t), setState)
  }, [live, scenario])

  const save = async () => {
    await api.saveSnapshot(scenario)
    setSnaps(await api.listSnapshots())
  }
  const compare = async () => {
    if (pick.a && pick.b) setDiff(await api.compareSnapshots(pick.a, pick.b))
  }
  const blocker = evidence?.suspects[0]

  return (
    <main>
      <h1>TachyonPulse</h1>
      <p className="warn">Sources: demo scenarios are SIMULATED; "live" = stalls ingested from a real detector (run scripts/feed_backend.py). Rankings are correlation, not proof of cause.</p>
      {error && <p className="err">Error: {error}</p>}
      {blocker && blocker.confidence !== 'low' && (
        <p className="alert">Event Loop Blocker suspected: <b>{blocker.function}</b> ({blocker.confidence} confidence)</p>
      )}
      <div className="row">
        <select value={scenario} onChange={(e) => setScenario(e.target.value)}>
          {SCENARIOS.map((s) => <option key={s}>{s}</option>)}
        </select>
        <input placeholder="search function..." value={search} onChange={(e) => setSearch(e.target.value)} />
        <button onClick={() => setLive(!live)}>{live ? 'Stop live' : 'Start live (2s)'}</button>
        <span>{state}</span>
        <button onClick={() => void load()}>Refresh data</button>
        <button onClick={save}>Save snapshot</button>
        <a href={scenario === "live" ? "/api/live/report" : `/api/demo/report?scenario=${scenario}`} target="_blank" rel="noreferrer">HTML report</a>
      </div>
      <Flame data={tree} search={search} />

      <h3>Suspected bottlenecks</h3>
      <table><thead><tr><th>Function</th><th>Score</th><th>Confidence</th><th>Why</th></tr></thead>
        <tbody>{evidence?.suspects.slice(0, 8).map((s) => (
          <tr key={s.function}><td>{s.function}</td><td>{s.score}</td><td>{s.confidence}</td>
            <td>{s.reasons[0]}</td></tr>))}</tbody></table>
      <ul className="small">{evidence?.limitations.map((l) => <li key={l}>{l}</li>)}</ul>

      {scenario === 'live' && (
        <>
          <h3>Detected stalls (live)</h3>
          {!stalls.length && <p>No stalls ingested. Run the simulator and feed_backend.py, then refresh.</p>}
          <table><thead><tr><th>Duration (ms)</th><th>Samples</th><th>Top frame</th></tr></thead>
            <tbody>{stalls.slice(-10).reverse().map((s) => (
              <tr key={s.start_ts}><td>{s.duration_ms.toFixed(1)}</td><td>{s.samples}</td><td>{s.top_frame}</td></tr>
            ))}</tbody></table>
        </>
      )}
      <h3>Snapshots and comparison</h3>
      <div className="row">
        <select onChange={(e) => setPick({ ...pick, a: Number(e.target.value) })} defaultValue="">
          <option value="" disabled>before</option>{snaps.map((s) => <option key={s.id} value={s.id}>#{s.id} {s.scenario}</option>)}
        </select>
        <select onChange={(e) => setPick({ ...pick, b: Number(e.target.value) })} defaultValue="">
          <option value="" disabled>after</option>{snaps.map((s) => <option key={s.id} value={s.id}>#{s.id} {s.scenario}</option>)}
        </select>
        <button onClick={compare}>Compare</button>
      </div>
      {diff.length > 0 && (
        <table><thead><tr><th>Function</th><th>Before</th><th>After</th><th>Delta</th></tr></thead>
          <tbody>{diff.slice(0, 8).map((d) => (
            <tr key={d.function} className={d.regressed ? 'reg' : ''}>
              <td>{d.function}</td><td>{d.before_share}</td><td>{d.after_share}</td><td>{d.delta}</td></tr>))}</tbody></table>
      )}
    </main>
  )
}
