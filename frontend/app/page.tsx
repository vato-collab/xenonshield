'use client'

import { useEffect, useState } from 'react'
import { Activity, AlertTriangle, Shield } from 'lucide-react'
import { Sidebar } from '@/components/Sidebar'
import { TopBar } from '@/components/TopBar'
import { StatCard } from '@/components/StatCard'
import { RiskFeed } from '@/components/RiskFeed'
import { Charts } from '@/components/Charts'
import { EnterprisePanel } from '@/components/EnterprisePanel'
import { ThresholdPanel } from '@/components/ThresholdPanel'
import { GraphPanel } from '@/components/GraphPanel'
import { apiFetch } from '@/lib/api'
import { getTenant } from '@/lib/tenant'

interface AlertItem {
  id: number
  risk_score: number
  severity: string
  reasons: string[]
  created_at: string
}

interface EventItem {
  id: number
  amount: number
  occurred_at: string
}

export default function Home() {
  const [tenant, setTenant] = useState(getTenant())
  const [alerts, setAlerts] = useState<AlertItem[]>([])
  const [events, setEvents] = useState<EventItem[]>([])
  const [loading, setLoading] = useState(true)
  const [warRoom, setWarRoom] = useState(false)

  const refresh = () => {
    setLoading(true)
    Promise.all([
      apiFetch(`/api/alerts?tenant_id=${tenant}`),
      apiFetch(`/api/events?tenant_id=${tenant}`)
    ])
      .then(([alertsData, eventsData]) => {
        setAlerts(alertsData)
        setEvents(eventsData)
      })
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    refresh()
    const interval = setInterval(refresh, 10000)
    return () => clearInterval(interval)
  }, [tenant])

  const runAttack = async () => {
    await apiFetch(`/api/demo/attack?tenant_id=${tenant}&intensity=18`, { method: 'POST' })
    refresh()
  }

  const totalRisk = alerts.reduce((acc, cur) => acc + cur.risk_score, 0)
  const avgRisk = alerts.length ? (totalRisk / alerts.length).toFixed(1) : '0.0'

  return (
    <div className={`min-h-screen p-6 ${warRoom ? 'animate-pulseGlow' : ''}`}>
      <div className="flex gap-6">
        <Sidebar />
        <main className="flex-1 flex flex-col gap-6">
          <TopBar tenant={tenant} onTenantChange={setTenant} />
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <StatCard title="Active Alerts" value={String(alerts.length)} trend="+12% vs last hour" icon={<AlertTriangle />} />
            <StatCard title="Avg Risk Score" value={avgRisk} trend="Stabilizing" icon={<Activity />} />
            <StatCard title="Cases Closed" value="18" trend="Auto-resolved" icon={<Shield />} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 flex flex-col gap-6">
              <div className="alien-card p-4 rounded-2xl flex items-center justify-between">
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Campaign Control</p>
                  <h2 className="text-xl text-white">Synthetic Attack Orchestration</h2>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setWarRoom((prev) => !prev)}
                    className="px-4 py-2 rounded-lg border border-plasma/40 text-plasma hover:bg-plasma/10 transition"
                  >
                    War Room {warRoom ? 'ON' : 'OFF'}
                  </button>
                  {process.env.NEXT_PUBLIC_DEMO_MODE === 'true' && (
                    <button
                      onClick={runAttack}
                      className="glow-border px-4 py-2 rounded-lg text-neon hover:bg-neon/10 transition animate-pulseGlow"
                    >
                      Run Sample Attack
                    </button>
                  )}
                </div>
              </div>
              {loading ? (
                <div className="alien-card p-6 rounded-2xl animate-pulse">Initializing threat grid...</div>
              ) : (
                <Charts alerts={alerts} events={events} />
              )}
              <EnterprisePanel />
              <GraphPanel />
            </div>
            <div className="flex flex-col gap-6">
              <RiskFeed tenant={tenant} />
              <ThresholdPanel />
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
