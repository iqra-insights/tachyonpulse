import { useEffect, useRef } from 'react'
import * as d3 from 'd3'
import flamegraph from 'd3-flame-graph'
import './d3-flamegraph.css'
import type { FlameNode } from './types'

export default function Flame({ data, search }: { data: FlameNode | null; search: string }) {
  const host = useRef<HTMLDivElement>(null)
  const chart = useRef(flamegraph().width(960))

  useEffect(() => {
    if (!host.current || !data) return
    d3.select(host.current).datum(data).call(chart.current as unknown as (s: unknown) => void)
  }, [data])

  useEffect(() => {
    if (!data || !host.current || !data.value) return
    if (search) chart.current.search(search)
    else chart.current.clear()
  }, [search, data])

  return <div ref={host} />
}
