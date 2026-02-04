'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { Sidebar } from '@/components/Sidebar'
import { TopBar } from '@/components/TopBar'
import { apiFetch } from '@/lib/api'
import { getTenant } from '@/lib/tenant'

interface AlertItem {
  id: number
  risk_score: number
  severity: string
  reasons: string[]
  created_at: string
}

export default function AlertsPage() {
  const [tenant, setTenant] = useState(getTenant())
  const [alerts, setAlerts] = useState<AlertItem[]>([])

  useEffect(() => {
    apiFetch(`/api/alerts?tenant_id=${tenant}`).then(setAlerts).catch(() => setAlerts([]))
  }, [tenant])

  return (
    <div className="min-h-screen p-6">
      <div className="flex gap-6">
        <Sidebar />
        <main className="flex-1 flex flex-col gap-6">
          <TopBar tenant={tenant} onTenantChange={setTenant} />
          <div className="alien-card rounded-2xl p-6">
            <h2 className="text-xl text-white mb-4">Alert Queue</h2>
            <div className="space-y-3">
              {alerts.map((alert) => (
                <Link
                  key={alert.id}
                  href={`/alerts/${alert.id}`}
                  className="block p-4 rounded-xl border border-neon/20 bg-slate-900/60 hover:border-neon/60 transition"
                >
                  <div className="flex items-center justify-between">
                    <p className="text-white">Alert #{alert.id}</p>
                    <span className="text-xs text-ember">{alert.severity}</span>
                  </div>
                  <p className="text-xs text-slate-400">Risk {alert.risk_score.toFixed(1)}</p>
                  <p className="text-xs text-slate-300 mt-1">{alert.reasons[0]}</p>
                </Link>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
