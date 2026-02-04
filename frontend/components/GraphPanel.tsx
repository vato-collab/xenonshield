export function GraphPanel() {
  return (
    <div className="alien-card p-5 rounded-2xl">
      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Entity Graph</p>
      <p className="text-lg text-white mt-2">Mule Ring Connections</p>
      <svg viewBox="0 0 320 160" className="w-full h-40 mt-3">
        <defs>
          <radialGradient id="nodeGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#67f3ff" stopOpacity="0.9" />
            <stop offset="100%" stopColor="#0a0f1f" stopOpacity="0" />
          </radialGradient>
        </defs>
        <line x1="40" y1="80" x2="120" y2="40" stroke="#67f3ff" strokeOpacity="0.4" />
        <line x1="40" y1="80" x2="120" y2="120" stroke="#67f3ff" strokeOpacity="0.4" />
        <line x1="120" y1="40" x2="220" y2="80" stroke="#9d7bff" strokeOpacity="0.5" />
        <line x1="120" y1="120" x2="220" y2="80" stroke="#9d7bff" strokeOpacity="0.5" />
        <line x1="220" y1="80" x2="290" y2="40" stroke="#ff5470" strokeOpacity="0.5" />
        <line x1="220" y1="80" x2="290" y2="120" stroke="#ff5470" strokeOpacity="0.5" />

        <circle cx="40" cy="80" r="12" fill="#67f3ff" />
        <circle cx="120" cy="40" r="10" fill="#9d7bff" />
        <circle cx="120" cy="120" r="10" fill="#9d7bff" />
        <circle cx="220" cy="80" r="14" fill="#67f3ff" />
        <circle cx="290" cy="40" r="10" fill="#ff5470" />
        <circle cx="290" cy="120" r="10" fill="#ff5470" />
      </svg>
      <p className="text-xs text-slate-400">Nodes represent accounts, edges represent shared device/IP signals.</p>
    </div>
  )
}
