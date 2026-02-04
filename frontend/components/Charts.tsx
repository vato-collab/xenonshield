'use client'

import { LineChart, Line, CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer, ScatterChart, Scatter, BarChart, Bar } from 'recharts'

interface AlertItem {
  id: number
  risk_score: number
  reasons: string[]
  created_at: string
}

interface EventItem {
  id: number
  amount: number
  occurred_at: string
}

export function Charts({ alerts, events }: { alerts: AlertItem[]; events: EventItem[] }) {
  const riskSeries = alerts.slice(0, 20).map((alert) => ({
    time: new Date(alert.created_at).toLocaleTimeString(),
    risk: alert.risk_score
  }))

  const scatter = alerts.slice(0, 30).map((alert, idx) => ({
    risk: alert.risk_score,
    cluster: idx % 3
  }))

  const reasonCounts: Record<string, number> = {}
  alerts.forEach((alert) => {
    alert.reasons.forEach((reason) => {
      reasonCounts[reason] = (reasonCounts[reason] || 0) + 1
    })
  })
  const reasons = Object.entries(reasonCounts)
    .slice(0, 6)
    .map(([reason, count]) => ({ reason: reason.slice(0, 16), count }))

  const velocity = events.slice(0, 24).map((event) => ({
    hour: new Date(event.occurred_at).getHours(),
    amount: event.amount
  }))

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="alien-card p-4 rounded-2xl">
        <p className="text-xs uppercase tracking-[0.3em] text-slate-400 mb-2">Risk Score Over Time</p>
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={riskSeries}>
              <CartesianGrid stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="time" tick={{ fill: '#94a3b8', fontSize: 10 }} />
              <YAxis tick={{ fill: '#94a3b8', fontSize: 10 }} />
              <Tooltip />
              <Line type="monotone" dataKey="risk" stroke="#67f3ff" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="alien-card p-4 rounded-2xl">
        <p className="text-xs uppercase tracking-[0.3em] text-slate-400 mb-2">Anomaly Clusters</p>
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart>
              <CartesianGrid stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="risk" tick={{ fill: '#94a3b8', fontSize: 10 }} />
              <YAxis dataKey="cluster" tick={{ fill: '#94a3b8', fontSize: 10 }} />
              <Tooltip />
              <Scatter data={scatter} fill="#9d7bff" />
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="alien-card p-4 rounded-2xl">
        <p className="text-xs uppercase tracking-[0.3em] text-slate-400 mb-2">Top Reasons</p>
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={reasons}>
              <CartesianGrid stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="reason" tick={{ fill: '#94a3b8', fontSize: 10 }} />
              <YAxis tick={{ fill: '#94a3b8', fontSize: 10 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#67f3ff" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="alien-card p-4 rounded-2xl">
        <p className="text-xs uppercase tracking-[0.3em] text-slate-400 mb-2">Velocity Heatmap</p>
        <div className="grid grid-cols-6 gap-2">
          {velocity.map((v, idx) => (
            <div
              key={idx}
              className="h-10 rounded-lg"
              style={{
                background: `rgba(103, 243, 255, ${Math.min(0.8, v.amount / 12000)})`
              }}
              title={`Hour ${v.hour}`}
            />
          ))}
        </div>
      </div>
    </div>
  )
}
