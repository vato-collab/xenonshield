export function getRole(): string {
  if (typeof window === 'undefined') return 'viewer'
  return localStorage.getItem('xs_role') || 'viewer'
}

export function setRole(role: string) {
  if (typeof window === 'undefined') return
  localStorage.setItem('xs_role', role)
}
