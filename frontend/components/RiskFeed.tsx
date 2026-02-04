'use client'

import { useEffect, useState } from 'react'
import { apiFetch, API_URL } from '@/lib/api'

interface AlertItem {
  id: number
  risk_score: number
  severity: string
  reasons: string[]
  created_at: string
}

interface StreamAlert {
  type: string
  alert_id: number
  tenant_id: string
  risk_score: number
  severity: string
  reasons: string[]
}

export function RiskFeed({ tenant }: { tenant: string }) {
  const [alerts, setAlerts] = useState<AlertItem[]>([])

  useEffect(() => {
    let active = true
    apiFetch(`/api/alerts?tenant_id=${tenant}`)
      .then((data) => {
        if (active) setAlerts(data)
      })
      .catch(() => setAlerts([]))

    return () => {
      active = false
    }
  }, [tenant])

  useEffect(() => {
    const ws = new WebSocket(API_URL.replace('http', 'ws') + '/ws/alerts')
    ws.onmessage = (event) => {
      const payload = JSON.parse(event.data) as StreamAlert
      if (payload.type === 'alert' && payload.tenant_id === tenant) {
        setAlerts((prev) => [
          {
            id: payload.alert_id,
            risk_score: payload.risk_score,
            severity: payload.severity,
            reasons: payload.reasons,
            created_at: new Date().toISOString()
          },
          ...prev
        ])
      }
    }

    return () => ws.close()
  }, [tenant])

  useEffect(() => {
    const interval = setInterval(() => {
      apiFetch(`/api/alerts?tenant_id=${tenant}`)
        .then((data) => setAlerts(data))
        .catch(() => null)
    }, 7000)

    return () => clearInterval(interval)
  }, [tenant])

  return (
    <div className="alien-card rounded-2xl p-4 h-full flex flex-col">
      <div className="flex items-center justify-between mb-3">
        <p className="text-sm uppercase tracking-[0.3em] text-slate-400">Live Risk Feed</p>
        <span className="text-xs text-neon animate-pulse">STREAMING</span>
      </div>
      <div className="flex-1 overflow-auto space-y-3">
        {alerts.slice(0, 12).map((alert) => (
          <div key={alert.id} className="p-3 rounded-xl border border-neon/20 bg-slate-900/60">
            <div className="flex items-center justify-between">
              <p className="text-sm text-white">Alert #{alert.id}</p>
              <span className="text-xs text-ember">{alert.severity}</span>
            </div>
            <p className="text-xs text-slate-400">Risk {alert.risk_score.toFixed(1)}</p>
            <p className="text-xs text-slate-300 mt-1">{alert.reasons[0]}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
