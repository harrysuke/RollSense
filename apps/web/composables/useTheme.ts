export type ThemePreference = 'light' | 'dark' | 'system'
export type ResolvedTheme = 'light' | 'dark'

const STORAGE_KEY = 'rollsense-theme'

const preference = ref<ThemePreference>('system')
const resolved = ref<ResolvedTheme>('light')
let listening = false

function prefersDark() {
  return typeof window !== 'undefined' && window.matchMedia('(prefers-color-scheme: dark)').matches
}

function applyTheme() {
  if (typeof document === 'undefined') return

  const dark = preference.value === 'dark' || (preference.value === 'system' && prefersDark())
  document.documentElement.classList.toggle('dark', dark)
  document.documentElement.style.colorScheme = dark ? 'dark' : 'light'
  resolved.value = dark ? 'dark' : 'light'

  const meta = document.querySelector<HTMLMetaElement>('meta[name="theme-color"]')
  if (meta) meta.content = dark ? '#0c1220' : '#f8fafc'
}

/** Shared theme state. Safe to call from any component. */
export function useTheme() {
  if (!listening && typeof window !== 'undefined') {
    listening = true

    const stored = window.localStorage.getItem(STORAGE_KEY)
    if (stored === 'light' || stored === 'dark') preference.value = stored
    applyTheme()

    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
      if (preference.value === 'system') applyTheme()
    })
  }

  function setTheme(next: ThemePreference) {
    preference.value = next
    if (typeof window !== 'undefined') {
      window.localStorage.setItem(STORAGE_KEY, next)
      applyTheme()
    }
  }

  return {
    preference: computed(() => preference.value),
    resolved: computed(() => resolved.value),
    setTheme,
    toggle: () => setTheme(resolved.value === 'dark' ? 'light' : 'dark'),
  }
}
