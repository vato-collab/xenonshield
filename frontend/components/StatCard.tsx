import { ReactNode } from 'react'

interface Props {
  title: string
  value: string
  trend: string
  icon?: ReactNode
}

export function StatCard({ title, value, trend, icon }: Props) {
  return (
    <div className="alien-card p-4 rounded-2xl">
      <div className="flex items-center justify-between">
        <p className="text-xs uppercase tracking-[0.3em] text-slate-400">{title}</p>
        <div className="text-neon">{icon}</div>
      </div>
      <p className="text-3xl font-semibold mt-2 text-white">{value}</p>
      <p className="text-xs text-emerald-300 mt-1">{trend}</p>
    </div>
  )
}
