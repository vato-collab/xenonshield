'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { API_URL, setToken, setRefreshToken } from '@/lib/api'
import { setRole } from '@/lib/auth'
import { PasswordResetPanel } from '@/components/PasswordResetPanel'

export default function LoginPage() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [lockout, setLockout] = useState<{ locked: boolean; locked_until?: string } | null>(null)
  const router = useRouter()

  const login = async () => {
    setError('')
    const res = await fetch(`${API_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    })

    if (!res.ok) {
      setError('Login failed')
      return
    }
    const data = await res.json()
    setToken(data.access_token)
    if (data.refresh_token) setRefreshToken(data.refresh_token)
    if (data.role) setRole(data.role)
    router.push('/')
  }

  useEffect(() => {
    if (!username) return
    fetch(`${API_URL}/api/auth/status?username=${encodeURIComponent(username)}`)
      .then((res) => res.json())
      .then((data) => setLockout(data))
      .catch(() => setLockout(null))
  }, [username])

  return (
    <div className="min-h-screen flex items-center justify-center p-6">
      <div className="w-full max-w-md">
        <div className="alien-card rounded-3xl p-10 text-center">
          <h1 className="text-2xl text-white mb-2">XenonShield</h1>
          <p className="text-sm text-slate-400 mb-6">Secure Ops Console Access</p>
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          className="w-full mb-3 px-4 py-2 rounded-lg bg-slate-900/70 border border-neon/30"
        />
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full mb-4 px-4 py-2 rounded-lg bg-slate-900/70 border border-neon/30"
        />
        {error && <p className="text-xs text-amber-400 mb-3">{error}</p>}
        {lockout?.locked && (
          <p className="text-xs text-danger mb-3">
            Account locked until {lockout.locked_until}
          </p>
        )}
        <button onClick={login} className="glow-border w-full py-2 rounded-lg text-neon">
          Enter Ops Console
        </button>
        <p className="text-xs text-slate-500 mt-4">Enterprise SSO / IAM recommended</p>
        </div>
        <PasswordResetPanel />
      </div>
    </div>
  )
}
