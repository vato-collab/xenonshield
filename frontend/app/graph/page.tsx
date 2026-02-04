'use client'

import { useEffect, useMemo, useRef, useState } from 'react'
import { Sidebar } from '@/components/Sidebar'
import { TopBar } from '@/components/TopBar'
import { apiFetch } from '@/lib/api'
import { getTenant } from '@/lib/tenant'

interface NodeItem {
  id: string
  type: string
  count: number
}

interface EdgeItem {
  source: string
  target: string
  type: string
  weight: number
}

export default function GraphPage() {
  const [tenant, setTenant] = useState(getTenant())
  const [nodes, setNodes] = useState<NodeItem[]>([])
  const [edges, setEdges] = useState<EdgeItem[]>([])
  const [filters, setFilters] = useState({
    account: true,
    device: true,
    ip: true,
    merchant: true
  })
  const [tick, setTick] = useState(0)
  const positionsRef = useRef<Record<string, { x: number; y: number; vx: number; vy: number }>>({})

  useEffect(() => {
    apiFetch(`/api/graph?tenant_id=${tenant}`)
      .then((data) => {
        setNodes(data.nodes)
        setEdges(data.edges)
      })
      .catch(() => {
        setNodes([])
        setEdges([])
      })
  }, [tenant])

  useEffect(() => {
    const ws = new WebSocket(`${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${window.location.hostname}:8000/ws/graph`)
    ws.onmessage = (event) => {
      const payload = JSON.parse(event.data)
      if (payload.type === 'graph_update' && payload.tenant_id === tenant) {
        apiFetch(`/api/graph?tenant_id=${tenant}`)
          .then((data) => {
            setNodes(data.nodes)
            setEdges(data.edges)
          })
          .catch(() => null)
      }
    }
    return () => ws.close()
  }, [tenant])

  const filteredNodes = useMemo(() => {
    return nodes.filter((n) => filters[n.type as keyof typeof filters]).slice(0, 80)
  }, [nodes, filters])

  const layout = useMemo(() => {
    const centerX = 360
    const centerY = 200
    const radius = 160
    return filteredNodes.map((node, idx) => {
      const existing = positionsRef.current[node.id]
      if (!existing) {
        const angle = (idx / Math.max(1, filteredNodes.length)) * Math.PI * 2
        positionsRef.current[node.id] = {
          x: centerX + Math.cos(angle) * radius + Math.random() * 10,
          y: centerY + Math.sin(angle) * radius + Math.random() * 10,
          vx: 0,
          vy: 0
        }
      }
      return { ...node, ...positionsRef.current[node.id] }
    })
  }, [filteredNodes, tick])

  const nodeLookup = Object.fromEntries(layout.map((n) => [n.id, n]))

  useEffect(() => {
    const nodesSnapshot = filteredNodes
    let raf = 0
    const step = () => {
      const centerX = 360
      const centerY = 200
      const damping = 0.85
      const repel = 1800
      const attract = 0.001

      nodesSnapshot.forEach((node) => {
        const pos = positionsRef.current[node.id]
        if (!pos) return
        let fx = (centerX - pos.x) * 0.002
        let fy = (centerY - pos.y) * 0.002

        nodesSnapshot.forEach((other) => {
          if (other.id === node.id) return
          const otherPos = positionsRef.current[other.id]
          if (!otherPos) return
          const dx = pos.x - otherPos.x
          const dy = pos.y - otherPos.y
          const dist2 = dx * dx + dy * dy + 40
          const force = repel / dist2
          fx += (dx / Math.sqrt(dist2)) * force
          fy += (dy / Math.sqrt(dist2)) * force
        })

        edges.forEach((edge) => {
          if (edge.source === node.id || edge.target === node.id) {
            const otherId = edge.source === node.id ? edge.target : edge.source
            const other = positionsRef.current[otherId]
            if (!other) return
            fx += (other.x - pos.x) * attract
            fy += (other.y - pos.y) * attract
          }
        })

        pos.vx = (pos.vx + fx) * damping
        pos.vy = (pos.vy + fy) * damping
        pos.x += pos.vx
        pos.y += pos.vy
      })

      setTick((t) => (t + 1) % 10000)
      raf = requestAnimationFrame(step)
    }
    raf = requestAnimationFrame(step)
    return () => cancelAnimationFrame(raf)
  }, [filteredNodes, edges])

  return (
    <div className="min-h-screen p-6">
      <div className="flex gap-6">
        <Sidebar />
        <main className="flex-1 flex flex-col gap-6">
          <TopBar tenant={tenant} onTenantChange={setTenant} />
          <div className="alien-card p-6 rounded-2xl">
            <h2 className="text-xl text-white">Graph Analytics</h2>
            <p className="text-xs text-slate-400">Entity graph derived from recent events (accounts, devices, IPs, merchants).</p>
            <div className="mt-4 flex flex-wrap gap-3 text-xs text-slate-300">
              {Object.entries(filters).map(([key, value]) => (
                <label key={key} className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={value}
                    onChange={(e) => setFilters((prev) => ({ ...prev, [key]: e.target.checked }))}
                  />
                  {key}
                </label>
              ))}
            </div>
            <div className="mt-4">
              <svg viewBox="0 0 720 420" className="w-full h-[420px]">
                {edges.map((edge, idx) => {
                  const source = nodeLookup[edge.source]
                  const target = nodeLookup[edge.target]
                  if (!source || !target) return null
                  return (
                    <line
                      key={idx}
                      x1={source.x}
                      y1={source.y}
                      x2={target.x}
                      y2={target.y}
                      stroke="rgba(103,243,255,0.35)"
                      strokeWidth={Math.max(1, edge.weight / 2)}
                    />
                  )
                })}
                {layout.map((node) => (
                  <g key={node.id}>
                    <circle
                      cx={node.x}
                      cy={node.y}
                      r={Math.min(18, 6 + node.count)}
                      fill={node.type === 'account' ? '#67f3ff' : node.type === 'device' ? '#9d7bff' : node.type === 'ip' ? '#ff5470' : '#ffb347'}
                      opacity={0.85}
                    />
                    <text x={node.x + 10} y={node.y + 4} fontSize="10" fill="#cbd5f5">
                      {node.id.slice(0, 12)}
                    </text>
                  </g>
                ))}
              </svg>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
