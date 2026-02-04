'use client'

import { useEffect, useState } from 'react'
import { Sidebar } from '@/components/Sidebar'
import { TopBar } from '@/components/TopBar'
import { apiFetch } from '@/lib/api'
import { getTenant } from '@/lib/tenant'
import { hasRole } from '@/lib/guard'

interface AlertItem {
  id: number
  risk_score: number
  severity: string
  reasons: string[]
  status: string
  assignee?: string
}

export default function TriagePage() {
  const [tenant, setTenant] = useState(getTenant())
  const [alerts, setAlerts] = useState<AlertItem[]>([])
  const [assignee, setAssignee] = useState('analyst')

  const refresh = () => {
    apiFetch(`/api/triage?tenant_id=${tenant}`).then(setAlerts).catch(() => setAlerts([]))
  }

  useEffect(() => {
    if (!hasRole('analyst')) {
      window.location.href = '/login'
      return
    }
    refresh()
  }, [tenant])

  useEffect(() => {
    const ws = new WebSocket(`${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${window.location.hostname}:8000/ws/triage`)
    ws.onmessage = (event) => {
      const payload = JSON.parse(event.data)
      if (payload.type === 'triage_update' && payload.tenant_id === tenant) {
        refresh()
      }
    }
    return () => ws.close()
  }, [tenant])

  const assign = async (alertId: number) => {
    await apiFetch(`/api/alerts/${alertId}?tenant_id=${tenant}`, {
      method: 'PATCH',
      body: JSON.stringify({ assignee, status: 'in_review' })
    })
    refresh()
  }

  const resolve = async (alertId: number) => {
    await apiFetch(`/api/alerts/${alertId}?tenant_id=${tenant}`, {
      method: 'PATCH',
      body: JSON.stringify({ status: 'resolved' })
    })
    refresh()
  }

  const autoAssign = async () => {
    await apiFetch(`/api/triage/auto-assign?tenant_id=${tenant}`, { method: 'POST' })
    refresh()
  }

  return (
    <div className="min-h-screen p-6">
      <div className="flex gap-6">
        <Sidebar />
        <main className="flex-1 flex flex-col gap-6">
          <TopBar tenant={tenant} onTenantChange={setTenant} />
          <div className="alien-card p-6 rounded-2xl">
            <h2 className="text-xl text-white">Alert Triage Queue</h2>
            <div className="flex items-center gap-3 mt-4">
              <input
                value={assignee}
                onChange={(e) => setAssignee(e.target.value)}
                className="px-3 py-2 rounded-lg bg-slate-900/70 border border-neon/20"
                placeholder="assignee"
              />
              <button onClick={refresh} className="glow-border px-4 py-2 rounded-lg text-neon">Refresh</button>
              <button onClick={autoAssign} className="px-4 py-2 rounded-lg border border-plasma/40 text-plasma">Auto-Assign</button>
            </div>
            <div className="mt-4 space-y-3">
              {alerts.map((alert) => (
                <div key={alert.id} className="p-4 rounded-xl border border-neon/20 bg-slate-900/60">
                  <div className="flex items-center justify-between">
                    <p className="text-white">Alert #{alert.id}</p>
                    <span className="text-xs text-ember">{alert.severity}</span>
                  </div>
                  <p className="text-xs text-slate-400">Risk {alert.risk_score.toFixed(1)} • Status {alert.status}</p>
                  <p className="text-xs text-slate-300 mt-1">{alert.reasons[0]}</p>
                  <div className="mt-3 flex gap-2">
                    <button onClick={() => assign(alert.id)} className="px-3 py-1 rounded-lg border border-plasma/40 text-plasma">Assign</button>
                    <button onClick={() => resolve(alert.id)} className="px-3 py-1 rounded-lg border border-neon/40 text-neon">Resolve</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
