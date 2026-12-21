declare module 'd3-flame-graph' {
  // Minimal typing: the library ships none.
  export interface FlameChart {
    (selection: unknown): void
    width(w: number): FlameChart
    search(term: string): void
    clear(): void
    resetZoom(): void
  }
  const flamegraph: () => FlameChart
  export default flamegraph
}
