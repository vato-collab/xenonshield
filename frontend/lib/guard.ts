import { getRole } from '@/lib/auth'

const order: Record<string, number> = { viewer: 1, analyst: 2, admin: 3 }

export function hasRole(minRole: string): boolean {
  const role = getRole()
  return (order[role] || 0) >= (order[minRole] || 0)
}
