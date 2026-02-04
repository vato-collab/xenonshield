'use client'

import { useEffect, useState } from 'react'
import { Sidebar } from '@/components/Sidebar'
import { TopBar } from '@/components/TopBar'
import { apiFetch } from '@/lib/api'
import { getTenant } from '@/lib/tenant'

interface CaseItem {
  id: number
  alert_id: number
  status: string
  assignee?: string
}

export default function CasesPage() {
  const [tenant, setTenant] = useState(getTenant())
  const [cases, setCases] = useState<CaseItem[]>([])
  const [alertId, setAlertId] = useState('')

  const refresh = () => {
    apiFetch(`/api/cases?tenant_id=${tenant}`).then(setCases).catch(() => setCases([]))
  }

  useEffect(() => {
    refresh()
  }, [tenant])

  const createCase = async () => {
    if (!alertId) return
    await apiFetch('/api/cases', {
      method: 'POST',
      body: JSON.stringify({ tenant_id: tenant, alert_id: Number(alertId) })
    })
    setAlertId('')
    refresh()
  }

  const summarize = async (caseId: number) => {
    const res = await apiFetch(`/api/cases/${caseId}/summary?tenant_id=${tenant}`)
    alert(res.summary)
  }

  return (
    <div className="min-h-screen p-6">
      <div className="flex gap-6">
        <Sidebar />
        <main className="flex-1 flex flex-col gap-6">
          <TopBar tenant={tenant} onTenantChange={setTenant} />
          <div className="alien-card p-6 rounded-2xl">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl text-white">Case Management</h2>
              <div className="flex gap-2">
                <input
                  value={alertId}
                  onChange={(e) => setAlertId(e.target.value)}
                  placeholder="Alert ID"
                  className="bg-slate-900/60 border border-neon/30 rounded-lg px-3 py-2 text-sm"
                />
                <button onClick={createCase} className="glow-border px-4 py-2 rounded-lg text-neon">
                  Create Case
                </button>
              </div>
            </div>
            <div className="space-y-3">
              {cases.map((c) => (
                <div key={c.id} className="p-4 rounded-xl border border-neon/20 bg-slate-900/60">
                  <div className="flex items-center justify-between">
                    <p className="text-white">Case #{c.id}</p>
                    <span className="text-xs text-emerald-300">{c.status}</span>
                  </div>
                  <p className="text-xs text-slate-400">Alert #{c.alert_id}</p>
                  <button
                    onClick={() => summarize(c.id)}
                    className="mt-2 text-xs text-plasma hover:text-neon transition"
                  >
                    Generate LLM Summary
                  </button>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
