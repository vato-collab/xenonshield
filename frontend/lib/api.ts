export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export function getToken(): string | null {
  if (typeof window === 'undefined') return null
  return localStorage.getItem('xs_token')
}

export function setToken(token: string) {
  if (typeof window === 'undefined') return
  localStorage.setItem('xs_token', token)
}

export function getRefreshToken(): string | null {
  if (typeof window === 'undefined') return null
  return localStorage.getItem('xs_refresh')
}

export function setRefreshToken(token: string) {
  if (typeof window === 'undefined') return
  localStorage.setItem('xs_refresh', token)
}

export async function apiFetch(path: string, options: RequestInit = {}) {
  const token = getToken()
  const headers = new Headers(options.headers || {})
  headers.set('Content-Type', 'application/json')
  if (token) headers.set('Authorization', `Bearer ${token}`)

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers
  })

  if (response.status === 401) {
    const refresh = getRefreshToken()
    if (refresh) {
      const refreshed = await fetch(`${API_URL}/api/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: refresh })
      })
      if (refreshed.ok) {
        const data = await refreshed.json()
        setToken(data.access_token)
        return apiFetch(path, options)
      }
    }
  }

  if (!response.ok) {
    const message = await response.text()
    throw new Error(message || 'Request failed')
  }

  return response.json()
}
