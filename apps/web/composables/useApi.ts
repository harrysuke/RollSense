import { toValue, type MaybeRefOrGetter } from 'vue'

/** Same-origin API client. On SSR Nuxt forwards the current request context;
 *  in the browser it uses the /v1 proxy without exposing an API origin. */
export function useApi() {
  return useRequestFetch()
}

/** SSR's local $fetch bypasses Nitro proxy rules in dev, so server-side
 *  requests go straight to the API origin. The browser keeps using /v1. */
export function useApiUrl(path: string) {
  const config = useRuntimeConfig()
  return import.meta.server ? `${config.public.apiOrigin}${path}` : path
}

/** Drop-in replacement for useFetch that resolves API URLs for SSR. */
export function useApiFetch<T = any>(path: MaybeRefOrGetter<string>, options: Record<string, any> = {}) {
  // Absolute SSR URLs bypass Nuxt's automatic request-header forwarding.
  const forwardedHeaders = import.meta.server ? useRequestHeaders(['cookie']) : {}
  // The server resolves to an absolute API origin while the browser keeps the
  // relative path, so useFetch would derive two different cache keys and the
  // client would refetch instead of reusing the SSR payload. Key on the raw
  // relative path so hydration reuses the server data.
  const rawPath = toValue(path)
  return useFetch<T>(() => useApiUrl(toValue(path)), {
    ...options,
    key: options.key || `api:${rawPath}`,
    headers: { ...forwardedHeaders, ...(options.headers || {}) },
  } as any)
}

export interface RollSenseUser {
  id: string
  email: string
  display_name: string
  role: 'READER' | 'CONTRIBUTOR' | 'EDITOR' | 'MODERATOR' | 'ADMIN'
}

export interface SearchHit {
  id: string
  slug: string
  name: string
  summary?: string
  difficulty?: string
  matched_alias?: string | null
  styles?: string[]
  mechanics?: string[]
  gi_or_nogi?: string
  min_belt?: string
  belt_category?: string
  video_count?: number
  score?: number
}

export interface SearchResponse {
  results: SearchHit[]
  facets: Record<string, Record<string, number>>
  total: number
  page: number
  per_page: number
  has_more: boolean
  took_ms: number
  degraded: boolean
  mode: string
  query_variants?: string[]
}
