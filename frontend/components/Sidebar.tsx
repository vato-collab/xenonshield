'use client'

import Link from 'next/link'
import { useEffect, useState } from 'react'
import { Shield, Activity, AlertTriangle, Gavel, FileText } from 'lucide-react'
import { getRole } from '@/lib/auth'

const nav = [
  { href: '/', label: 'Ops Console', icon: Shield },
  { href: '/alerts', label: 'Alerts', icon: AlertTriangle },
  { href: '/cases', label: 'Cases', icon: Gavel },
  { href: '/audit', label: 'Audit', icon: FileText },
  { href: '/graph', label: 'Graph', icon: Shield },
  { href: '/triage', label: 'Triage', icon: AlertTriangle },
  { href: '/calibration', label: 'Calibration', icon: Activity },
  { href: '/login', label: 'Login', icon: Activity }
]

export function Sidebar() {
  const [role, setRole] = useState('viewer')

  useEffect(() => {
    setRole(getRole())
  }, [])

  return (
    <aside className="alien-card w-64 p-6 flex flex-col gap-6">
      <div className="flex items-center gap-3">
        <div className="h-10 w-10 rounded-full bg-neon/20 flex items-center justify-center text-neon">XS</div>
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-slate-400">XenonShield</p>
          <p className="text-lg font-semibold text-white">Ops Console</p>
        </div>
      </div>
      <nav className="flex flex-col gap-3">
        {nav.map((item) => (
          role !== 'admin' && item.href === '/audit' ? null : (
          <Link
            key={item.href}
            href={item.href}
            className="flex items-center gap-3 text-slate-200 hover:text-neon transition"
          >
            <item.icon className="h-4 w-4" />
            <span>{item.label}</span>
          </Link>
          )
        ))}
      </nav>
      <div className="mt-auto text-xs text-slate-500">Enterprise-grade anomaly command center.</div>
    </aside>
  )
}
