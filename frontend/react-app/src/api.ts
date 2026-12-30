import type { DiffRow, Evidence, FlameNode, SnapshotRow, StallRow } from './types'

async function j<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init)
  if (!r.ok) throw new Error(`${url} -> HTTP ${r.status}`)
  return r.json() as Promise<T>
}

export const getFlame = (scenario: string) => j<FlameNode>(scenario === 'live' ? '/api/live/flamegraph' : `/api/demo/flamegraph?scenario=${scenario}`)
export const getEvidence = (scenario: string) => j<Evidence>(scenario === 'live' ? '/api/live/evidence' : `/api/demo/evidence?scenario=${scenario}`)
export const saveSnapshot = (scenario: string) => j<{ id: number }>(`/api/snapshots?scenario=${scenario}`, { method: 'POST' })
export const listSnapshots = () => j<SnapshotRow[]>('/api/snapshots')
export const compareSnapshots = (a: number, b: number) => j<DiffRow[]>(`/api/snapshots/compare?a=${a}&b=${b}`)

export function openStream(scenario: string, onTree: (t: FlameNode, seq: number) => void,
                           onState: (s: string) => void): () => void {
  let ws: WebSocket | null = null
  let stopped = false
  let retry: number | undefined
  const connect = () => {
    const proto = location.protocol === 'https:' ? 'wss' : 'ws'
    ws = new WebSocket(`${proto}://${location.host}/ws/stream?scenario=${scenario}&interval=2`)
    ws.onopen = () => onState('live')
    ws.onmessage = (e) => { const m = JSON.parse(e.data); onTree(m.tree, m.seq) }
    ws.onclose = () => {
      if (stopped) return
      onState('disconnected, retrying in 3s')
      retry = window.setTimeout(connect, 3000)   // graceful reconnect
    }
  }
  connect()
  return () => { stopped = true; window.clearTimeout(retry); ws?.close(); onState('stopped') }
}

export const getLiveStalls = () => j<StallRow[]>("/api/live/stalls")
