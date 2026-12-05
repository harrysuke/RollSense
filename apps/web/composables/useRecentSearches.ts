const STORAGE_KEY = 'rollsense-recent-searches'
const MAX_ITEMS = 6

const recent = ref<string[]>([])
let hydrated = false

/** Persisted recent search terms, shared across the app. */
export function useRecentSearches() {
  function hydrate() {
    if (hydrated || typeof window === 'undefined') return
    hydrated = true
    try {
      const stored = JSON.parse(window.localStorage.getItem(STORAGE_KEY) || '[]')
      if (Array.isArray(stored)) recent.value = stored.filter((item): item is string => typeof item === 'string').slice(0, MAX_ITEMS)
    } catch {
      recent.value = []
    }
  }

  function persist() {
    if (typeof window === 'undefined') return
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(recent.value))
    } catch {
      // Storage may be unavailable (private mode, quota); recents still work in memory.
    }
  }

  function remember(term: string) {
    const value = term.trim()
    if (value.length < 2) return
    recent.value = [value, ...recent.value.filter((item) => item.toLowerCase() !== value.toLowerCase())].slice(0, MAX_ITEMS)
    persist()
  }

  function remove(term: string) {
    recent.value = recent.value.filter((item) => item !== term)
    persist()
  }

  function clear() {
    recent.value = []
    persist()
  }

  return {
    recent: computed(() => recent.value),
    hydrate,
    remember,
    remove,
    clear,
  }
}
