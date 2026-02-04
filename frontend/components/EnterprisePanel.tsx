import { ShieldCheck, FileLock2, BadgeCheck } from 'lucide-react'

export function EnterprisePanel() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div className="alien-card p-5 rounded-2xl">
        <div className="flex items-center gap-3">
          <ShieldCheck className="text-neon" />
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-slate-400">SOC2 Posture</p>
            <p className="text-lg text-white">94% Control Coverage</p>
          </div>
        </div>
        <p className="text-xs text-slate-400 mt-3">Access, change management, audit logging, incident response mapped to SOC2.</p>
      </div>
      <div className="alien-card p-5 rounded-2xl">
        <div className="flex items-center gap-3">
          <FileLock2 className="text-plasma" />
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Compliance Export</p>
            <p className="text-lg text-white">SIEM / CSV / API Ready</p>
          </div>
        </div>
        <p className="text-xs text-slate-400 mt-3">One-click export of cases, audit trails, and evidence snapshots.</p>
      </div>
      <div className="alien-card p-5 rounded-2xl">
        <div className="flex items-center gap-3">
          <BadgeCheck className="text-emerald-300" />
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Case SLA</p>
            <p className="text-lg text-white">6m Median Triage</p>
          </div>
        </div>
        <p className="text-xs text-slate-400 mt-3">Auto-priority routing and analyst playbooks keep SLAs tight.</p>
      </div>
    </div>
  )
}
