'use client'

import { useEffect, useState } from 'react'
import { apiFetch } from '@/lib/api'
import { setTenant as persistTenant } from '@/lib/tenant'

interface Tenant {
  tenant_id: string
  name: string
}

interface Props {
  tenant: string
  onTenantChange: (tenant: string) => void
}

export function TopBar({ tenant, onTenantChange }: Props) {
  const [tenants, setTenants] = useState<Tenant[]>([])

  useEffect(() => {
    apiFetch('/api/tenants')
      .then(setTenants)
      .catch(() => setTenants([]))
  }, [])

  return (
    <div className="flex items-center justify-between">
      <div>
        <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Real-time posture</p>
        <h1 className="text-3xl font-semibold text-white">XenonShield Threat Grid</h1>
      </div>
      <div className="flex items-center gap-4">
        <select
          value={tenant}
          onChange={(e) => {
            onTenantChange(e.target.value)
            persistTenant(e.target.value)
          }}
          className="bg-panel border border-neon/30 text-white px-4 py-2 rounded-lg"
        >
          {tenants.map((t) => (
            <option key={t.tenant_id} value={t.tenant_id}>
              {t.name}
            </option>
          ))}
        </select>
        <button className="glow-border px-4 py-2 rounded-lg text-neon hover:bg-neon/10 transition">
          Neural Sync
        </button>
      </div>
    </div>
  )
}
