'use client'

import { useEffect, useState } from 'react'
import { Sidebar } from '@/components/Sidebar'
import { apiFetch } from '@/lib/api'
import { hasRole } from '@/lib/guard'

interface AuditItem {
  id: number
  actor: string
  action: string
  target?: string
  created_at: string
}

export default function AuditPage() {
  const [items, setItems] = useState<AuditItem[]>([])

  useEffect(() => {
    if (!hasRole('admin')) {
      window.location.href = '/login'
      return
    }
    apiFetch('/api/audit?limit=200').then(setItems).catch(() => setItems([]))
  }, [])

  return (
    <div className="min-h-screen p-6">
      <div className="flex gap-6">
        <Sidebar />
        <main className="flex-1">
          <div className="alien-card p-6 rounded-2xl">
            <h2 className="text-xl text-white mb-4">Audit Trail</h2>
            <div className="space-y-2">
              {items.map((item) => (
                <div key={item.id} className="p-3 rounded-xl border border-neon/20 bg-slate-900/60">
                  <div className="flex items-center justify-between">
                    <p className="text-white text-sm">{item.action}</p>
                    <span className="text-xs text-slate-400">{new Date(item.created_at).toLocaleString()}</span>
                  </div>
                  <p className="text-xs text-slate-400">Actor: {item.actor} {item.target ? `• Target: ${item.target}` : ''}</p>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
