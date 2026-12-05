<script setup lang="ts">
import { ChevronLeft, ChevronRight, Info, SearchX, SlidersHorizontal, X } from 'lucide-vue-next'
import type { SearchResponse } from '~/composables/useApi'
import { humanize } from '~/composables/format'

useHead({ title: 'Search' })

const route = useRoute()
const router = useRouter()

function csv(key: string): string[] {
  const value = route.query[key]
  const raw = Array.isArray(value) ? value.join(',') : (value || '')
  return String(raw).split(',').map((v) => v.trim()).filter(Boolean)
}

const q = computed(() => typeof route.query.q === 'string' ? route.query.q : '')
const page = computed(() => Math.max(1, Number(route.query.page) || 1))
const perPage = 12

const endpoint = computed(() => {
  const params = new URLSearchParams()
  params.set('q', q.value)
  params.set('page', String(page.value))
  params.set('per_page', String(perPage))
  for (const key of ['styles', 'mechanics', 'rule_sets', 'gi_or_nogi', 'belt', 'from']) {
    const values = csv(key)
    if (values.length) params.set(key, values.join(','))
  }
  return `/v1/search?${params.toString()}`
})

const { data, pending, error, refresh } = await useApiFetch<SearchResponse>(endpoint, {
  watch: [endpoint],
  default: () => ({ results: [], facets: {}, total: 0, page: 1, per_page: perPage, has_more: false, took_ms: 0, degraded: true, mode: '' }),
})

function toggle(key: string, value: string) {
  const values = csv(key)
  const next = values.includes(value) ? values.filter((v) => v !== value) : [...values, value]
  router.push({ query: { ...route.query, [key]: next.join(',') || undefined, page: undefined } })
}

function clearFilters() {
  router.push({ query: { q: q.value || undefined } })
}

function goPage(next: number) {
  router.push({ query: { ...route.query, page: next > 1 ? String(next) : undefined } })
}

const facetGroups = computed(() => [
  { key: 'styles', label: 'Style', values: data.value?.facets?.styles || {} },
  { key: 'gi_or_nogi', label: 'Context', values: data.value?.facets?.gi_or_nogi || {} },
  { key: 'mechanics', label: 'Mechanic', values: data.value?.facets?.mechanics || {} },
  { key: 'belt', label: 'Belt category', values: data.value?.facets?.min_belt || {} },
  { key: 'from', label: 'Starting position', values: data.value?.facets?.from_positions || {} },
])

const activeCount = computed(() => ['styles', 'mechanics', 'rule_sets', 'gi_or_nogi', 'belt', 'from'].reduce((sum, key) => sum + csv(key).length, 0))
const totalPages = computed(() => Math.max(1, Math.ceil((data.value?.total || 0) / perPage)))
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
    <div class="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
      <div class="max-w-2xl">
        <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Alias-aware search</p>
        <h1 class="section-title mt-2">{{ q ? `Results for “${q}”` : 'Explore the catalogue' }}</h1>
        <p class="mt-2 text-sm text-ink-500">
          Names, regional aliases and controlled synonyms are searched together. Queries are tolerant of small spelling mistakes.
        </p>
      </div>
      <div class="w-full max-w-xl">
        <SearchBox :initial-query="q" />
      </div>
    </div>

    <div v-if="data?.query_variants?.length && q" class="mt-5 flex flex-wrap items-center gap-2 text-xs text-ink-500">
      <span class="font-semibold">Expanded to</span>
      <span v-for="variant in data.query_variants.slice(0, 6)" :key="variant" class="chip py-0.5">{{ variant }}</span>
    </div>

    <div class="mt-8 grid gap-6 lg:grid-cols-[260px_1fr]">
      <aside class="card h-fit p-5">
        <div class="flex items-center justify-between">
          <h2 class="flex items-center gap-2 text-sm font-bold text-ink-900"><SlidersHorizontal :size="15" /> Filters</h2>
          <button v-if="activeCount" class="text-xs font-semibold text-brand-700 hover:underline" @click="clearFilters">Clear</button>
        </div>

        <div v-for="group in facetGroups" :key="group.key" class="mt-5 border-t border-ink-100 pt-4 first:mt-3 first:border-0 first:pt-0">
          <p class="label">{{ group.label }}</p>
          <div v-if="Object.keys(group.values).length" class="flex flex-wrap gap-1.5">
            <button
              v-for="(count, value) in group.values"
              :key="value"
              class="chip"
              :class="csv(group.key).includes(value) ? 'chip-active' : 'hover:border-brand-200'"
              @click="toggle(group.key, value)"
            >
              {{ humanize(group.key === 'from' ? value.replace(/-/g, ' ') : value) }}
              <span class="text-ink-400">{{ count }}</span>
            </button>
          </div>
          <p v-else class="text-xs text-ink-400">No values for this query</p>
        </div>
      </aside>

      <div>
        <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
          <p class="text-sm text-ink-600">
            <span v-if="pending" class="text-ink-400">Searching…</span>
            <template v-else>
              <strong class="font-display text-lg font-bold text-ink-900">{{ data?.total || 0 }}</strong>
              {{ data?.total === 1 ? 'technique' : 'techniques' }}
              <span v-if="data?.took_ms" class="ml-2 text-xs text-ink-400">· {{ data.took_ms }} ms</span>
            </template>
          </p>
          <p class="inline-flex items-center gap-1.5 text-xs text-ink-400">
            <Info :size="13" /> {{ data?.mode || 'index' }} index
            <span v-if="data?.degraded" class="badge bg-amber-50 text-amber-700">offline-compatible</span>
          </p>
        </div>

        <div v-if="error" class="card border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">
          Search is unavailable right now. Please retry.
        </div>

        <div v-else-if="!pending && !data?.results?.length" class="card grid place-items-center px-6 py-16 text-center">
          <SearchX :size="30" class="text-ink-300" />
          <h2 class="mt-4 font-display text-lg font-bold text-ink-800">No matching techniques</h2>
          <p class="mt-2 max-w-sm text-sm text-ink-500">Try a shorter term, clear filters, or search by an alias such as “juji gatame” or “keylock”.</p>
          <button class="btn-secondary mt-5" @click="clearFilters">Clear filters</button>
        </div>

        <div v-else class="grid gap-4 sm:grid-cols-2 xl:grid-cols-3" :class="pending ? 'opacity-60' : ''">
          <TechniqueCard v-for="hit in data?.results" :key="hit.id" :technique="hit" />
        </div>

        <div v-if="totalPages > 1" class="mt-8 flex items-center justify-center gap-3">
          <button class="btn-secondary" :disabled="page <= 1" @click="goPage(page - 1)">
            <ChevronLeft :size="15" /> Previous
          </button>
          <span class="text-sm font-semibold text-ink-600">Page {{ page }} of {{ totalPages }}</span>
          <button class="btn-secondary" :disabled="!data?.has_more" @click="goPage(page + 1)">
            Next <ChevronRight :size="15" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
