export interface FlameNode { name: string; value: number; children: FlameNode[] }
export interface Suspect {
  function: string; score: number; confidence: string; stalls_seen: number; reasons: string[]
}
export interface Evidence { stall_count: number; total_stalled_ms: number; suspects: Suspect[]; limitations: string[] }
export interface SnapshotRow { id: number; ts: number; scenario: string; bytes: number }
export interface DiffRow { function: string; before_share: number; after_share: number; delta: number; regressed: boolean }

export interface StallRow { start_ts: number; duration_ms: number; samples: number; top_frame: string | null }
