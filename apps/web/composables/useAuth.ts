import type { RollSenseUser } from './useApi'

export const DEMO_ACCOUNTS = [
  { email: 'reader@rollsense.dev', label: 'Reader', role: 'READER' },
  { email: 'contributor@rollsense.dev', label: 'Contributor', role: 'CONTRIBUTOR' },
  { email: 'editor@rollsense.dev', label: 'Editor', role: 'EDITOR' },
  { email: 'moderator@rollsense.dev', label: 'Moderator', role: 'MODERATOR' },
  { email: 'admin@rollsense.dev', label: 'Admin', role: 'ADMIN' },
] as const

export function useAuth() {
  const user = useState<RollSenseUser | null>('rollsense-user', () => null)
  const ready = useState<boolean>('rollsense-auth-ready', () => false)

  async function refresh() {
    try {
      const api = useApi()
      const response = await api<{ user: RollSenseUser | null }>('/v1/auth/me')
      user.value = response.user
    } catch {
      user.value = null
    } finally {
      ready.value = true
    }
  }

  async function login(email: string) {
    const api = useApi()
    await api('/v1/auth/demo-login', { method: 'POST', body: { email } })
    await refresh()
  }

  async function logout() {
    const api = useApi()
    await api('/v1/auth/logout', { method: 'POST' })
    user.value = null
  }

  const can = (...roles: RollSenseUser['role'][]) => Boolean(user.value && roles.includes(user.value.role))

  return { user, ready, refresh, login, logout, can }
}
