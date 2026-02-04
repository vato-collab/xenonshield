'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { Sidebar } from '@/components/Sidebar'
import { apiFetch } from '@/lib/api'
import { getTenant } from '@/lib/tenant'

interface AlertDetail {
  id: number
  tenant_id: string
  event_id: string
  risk_score: number
  severity: string
  reasons: string[]
  model_scores: Record<string, any>
  created_at: string
}

export default function AlertDetailPage() {
  const params = useParams()
  const [alert, setAlert] = useState<AlertDetail | null>(null)
  const [event, setEvent] = useState<Record<string, unknown> | null>(null)
  const tenant = getTenant()

  useEffect(() => {
    if (!params?.id) return
    apiFetch(`/api/alerts/${params.id}?tenant_id=${tenant}`)
      .then((data) => {
        setAlert(data)
        return apiFetch(`/api/events/${data.event_id}?tenant_id=${data.tenant_id}`)
      })
      .then(setEvent)
      .catch(() => {
        setAlert(null)
        setEvent(null)
      })
  }, [params])

  return (
    <div className="min-h-screen p-6">
      <div className="flex gap-6">
        <Sidebar />
        <main className="flex-1">
          <div className="alien-card rounded-2xl p-6">
            <h2 className="text-xl text-white mb-4">Alert Detail</h2>
            {!alert ? (
              <p className="text-slate-400">Loading...</p>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Risk Score</p>
                  <p className="text-4xl text-neon">{alert.risk_score.toFixed(1)}</p>
                  <p className="text-xs text-ember">Severity: {alert.severity}</p>
                  <div className="mt-4">
                    <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Reasons</p>
                    <ul className="mt-2 space-y-2">
                      {alert.reasons.map((reason, idx) => (
                        <li key={idx} className="text-sm text-slate-200">{reason}</li>
                      ))}
                    </ul>
                  </div>
                </div>
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Model Scores</p>
                  <div className="space-y-2 mt-2">
                    {Object.entries(alert.model_scores || {}).map(([key, value]) => {
                      if (typeof value === 'object') return null
                      return (
                        <div key={key} className="flex justify-between text-sm text-slate-300">
                          <span>{key}</span>
                          <span>{Number(value).toFixed(2)}</span>
                        </div>
                      )
                    })}
                  </div>
                  {alert.model_scores?.feature_contrib && (
                    <div className="mt-4">
                      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Feature Contributions</p>
                      <div className="mt-2 space-y-1 text-xs text-slate-300">
                        {Object.entries(alert.model_scores.feature_contrib).map(([key, value]) => (
                          <div key={key} className="flex justify-between">
                            <span>{key}</span>
                            <span className="text-neon">{Number(value).toFixed(2)}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  <div className="mt-6">
                    <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Raw Event</p>
                    <pre className="text-xs bg-slate-900/60 p-3 rounded-xl overflow-auto">
{JSON.stringify(event || alert, null, 2)}
                    </pre>
                  </div>
                </div>
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  )
}
