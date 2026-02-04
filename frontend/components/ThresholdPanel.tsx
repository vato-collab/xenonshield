export function ThresholdPanel() {
  const rows = [
    { name: 'Velocity (5m)', value: '≥ 5 txns' },
    { name: 'Amount', value: '≥ $5,000' },
    { name: 'Impossible Travel', value: '≥ 900 km/h' },
    { name: 'IsolationForest', value: '≥ 0.60' }
  ]

  return (
    <div className="alien-card p-5 rounded-2xl">
      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Threat Tuning</p>
      <p className="text-lg text-white mt-2">Dynamic Thresholds</p>
      <div className="mt-4 space-y-2">
        {rows.map((row) => (
          <div key={row.name} className="flex items-center justify-between text-sm text-slate-300">
            <span>{row.name}</span>
            <span className="text-neon">{row.value}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
