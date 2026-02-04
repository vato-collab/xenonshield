'use client'

import { useEffect, useState } from 'react'
import { Sidebar } from '@/components/Sidebar'
import { TopBar } from '@/components/TopBar'
import { apiFetch } from '@/lib/api'
import { getTenant } from '@/lib/tenant'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import { hasRole } from '@/lib/guard'

export default function CalibrationPage() {
  const [tenant, setTenant] = useState(getTenant())
  const [data, setData] = useState<{ hist: { bucket: string; count: number }[]; severities: Record<string, number>; avg_risk: number; count: number } | null>(null)

  useEffect(() => {
    if (!hasRole('analyst')) {
      window.location.href = '/login'
      return
    }
    apiFetch(`/api/analytics/calibration?tenant_id=${tenant}`)
      .then(setData)
      .catch(() => setData(null))
  }, [tenant])

  return (
    <div className="min-h-screen p-6">
      <div className="flex gap-6">
        <Sidebar />
        <main className="flex-1 flex flex-col gap-6">
          <TopBar tenant={tenant} onTenantChange={setTenant} />
          <div className="alien-card p-6 rounded-2xl">
            <h2 className="text-xl text-white">Calibration Dashboard</h2>
            <p className="text-xs text-slate-400">Risk score distribution and severity mix for model tuning.</p>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-6">
              <div className="alien-card p-4 rounded-2xl">
                <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Avg Risk</p>
                <p className="text-3xl text-neon mt-2">{data?.avg_risk ?? 0}</p>
              </div>
              <div className="alien-card p-4 rounded-2xl">
                <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Alerts</p>
                <p className="text-3xl text-white mt-2">{data?.count ?? 0}</p>
              </div>
              <div className="alien-card p-4 rounded-2xl">
                <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Severity Mix</p>
                <div className="mt-3 text-xs text-slate-300 space-y-1">
                  {data?.severities && Object.entries(data.severities).map(([key, value]) => (
                    <div key={key} className="flex justify-between">
                      <span>{key}</span>
                      <span className="text-ember">{value}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
            <div className="mt-6 h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.hist || []}>
                  <XAxis dataKey="bucket" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                  <YAxis tick={{ fill: '#94a3b8', fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#67f3ff" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
