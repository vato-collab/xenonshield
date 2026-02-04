export const DEFAULT_TENANT = 'orion-bank'

export function getTenant(): string {
  if (typeof window === 'undefined') return DEFAULT_TENANT
  return localStorage.getItem('xs_tenant') || DEFAULT_TENANT
}

export function setTenant(value: string) {
  if (typeof window === 'undefined') return
  localStorage.setItem('xs_tenant', value)
}
