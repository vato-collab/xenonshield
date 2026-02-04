declare global {
  interface Window {
    __XENON_CONFIG__?: {
      API_URL?: string
      DEMO_MODE?: boolean
    }
  }
}

export function getRuntimeConfig(): { apiUrl: string; demoMode: boolean } {
  if (typeof window !== 'undefined' && window.__XENON_CONFIG__) {
    return {
      apiUrl: window.__XENON_CONFIG__.API_URL || '',
      demoMode: Boolean(window.__XENON_CONFIG__.DEMO_MODE)
    }
  }

  const demoMode = process.env.NEXT_PUBLIC_DEMO_MODE === 'true'
  const apiUrl =
    process.env.NEXT_PUBLIC_API_URL ||
    (process.env.NODE_ENV === 'development' ? 'http://localhost:8000' : '')

  return { apiUrl, demoMode }
}
