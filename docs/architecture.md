# Architecture

```mermaid
flowchart LR
  A[FastAPI workload simulator] --> B[Heartbeat task]
  B --> C[Watchdog thread]
  C --> D[Stall events and stack samples]
  A --> E[Request latency log]
  D --> F[Validated ingest API]
  E --> F
  F --> G[(SQLite)]
  G --> H[EvidenceGraph]
  G --> I[Flame graph and snapshot diff]
  H --> J[Dashboard and HTML report]
  I --> J
```

The heartbeat runs on the event loop. A watchdog thread detects late beats, samples the event-loop thread, and closes an event when the beat resumes. The simulator records request latencies. The feed script serializes events and request records into FastAPI; SQLite deduplicates records. EvidenceGraph scores sampled functions and displays caveats. The original React application is optional; the local HTML dashboard works without CDN or Node. The Tachyon adapter is an unverified external-attach path.
