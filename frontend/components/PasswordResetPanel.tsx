'use client'

import { useState } from 'react'
import { API_URL } from '@/lib/api'

export function PasswordResetPanel() {
  const [username, setUsername] = useState('analyst')
  const [token, setToken] = useState('')
  const [newPassword, setNewPassword] = useState('NewPass123!')
  const [message, setMessage] = useState('')

  const requestReset = async () => {
    setMessage('')
    const res = await fetch(`${API_URL}/api/auth/request-reset`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username })
    })
    const data = await res.json()
    if (data.reset_token) {
      setToken(data.reset_token)
      setMessage('Reset token issued (demo).')
    } else {
      setMessage('If the account exists, a reset token was issued.')
    }
  }

  const resetPassword = async () => {
    setMessage('')
    const res = await fetch(`${API_URL}/api/auth/reset`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token, new_password: newPassword })
    })
    if (res.ok) {
      setMessage('Password updated. You can log in with the new password.')
    } else {
      const text = await res.text()
      setMessage(text || 'Reset failed')
    }
  }

  return (
    <div className="alien-card rounded-2xl p-6 mt-6">
      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Password Reset</p>
      <div className="mt-3 grid grid-cols-1 md:grid-cols-3 gap-3">
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          className="px-3 py-2 rounded-lg bg-slate-900/70 border border-neon/20"
          placeholder="username"
        />
        <button onClick={requestReset} className="glow-border px-4 py-2 rounded-lg text-neon">
          Request Reset
        </button>
        <input
          value={token}
          onChange={(e) => setToken(e.target.value)}
          className="px-3 py-2 rounded-lg bg-slate-900/70 border border-neon/20"
          placeholder="reset token"
        />
        <input
          value={newPassword}
          onChange={(e) => setNewPassword(e.target.value)}
          className="px-3 py-2 rounded-lg bg-slate-900/70 border border-neon/20"
          placeholder="new password"
        />
        <button onClick={resetPassword} className="px-4 py-2 rounded-lg border border-plasma/40 text-plasma">
          Apply Reset
        </button>
      </div>
      {message && <p className="text-xs text-slate-300 mt-3">{message}</p>}
    </div>
  )
}
