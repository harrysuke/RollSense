<script setup lang="ts">
import {
  ArrowRight,
  Award,
  BookOpenText,
  Clock3,
  CornerDownLeft,
  GitBranch,
  LoaderCircle,
  Search,
  SearchX,
  ShieldCheck,
  Sparkles,
  UserRound,
  X,
} from 'lucide-vue-next'
import type { Component } from 'vue'
import type { SearchHit, SearchResponse } from '~/composables/useApi'
import { humanize } from '~/composables/format'
import { useRecentSearches } from '~/composables/useRecentSearches'
import { useSearchModal } from '~/composables/useSearchModal'

type Row =
  | { kind: 'recent'; key: string; term: string }
  | { kind: 'result'; key: string; hit: SearchHit }
  | { kind: 'quick'; key: string; label: string; hint: string; to: string; icon: Component }
  | { kind: 'all'; key: string; label: string }

const { isOpen, close } = useSearchModal()
const { recent, hydrate, remember, remove, clear } = useRecentSearches()
const router = useRouter()
const api = useApi()

const query = ref('')
const results = ref<SearchHit[]>([])
const loading = ref(false)
const active = ref(-1)
const inputEl = ref<HTMLInputElement | null>(null)
const dialogEl = ref<HTMLElement | null>(null)

let timer: ReturnType<typeof setTimeout> | null = null
let requestId = 0
let previousOverflow = ''

const quickLinks: Array<{ label: string; hint: string; to: string; icon: Component }> = [
  { label: 'Graph explorer', hint: 'Follow typed transitions', to: '/explore', icon: GitBranch },
  { label: 'All techniques', hint: 'Browse the reviewed catalogue', to: '/techniques', icon: BookOpenText },
  { label: 'Belt progression', hint: 'See the path from white to black', to: '/belts', icon: Award },
  { label: 'Positions', hint: 'Guarded states in the graph', to: '/positions', icon: Sparkles },
  { label: 'Contribute', hint: 'Suggest a reviewed change', to: '/contribute', icon: UserRound },
  { label: 'Review queue', hint: 'Moderation and provenance', to: '/moderation', icon: ShieldCheck },
]

const term = computed(() => query.value.trim())
const rows = computed<Row[]>(() => {
  if (term.value.length >= 1) {
    return [
      ...results.value.map((hit): Row => ({ kind: 'result', key: `hit-${hit.id}`, hit })),
      { kind: 'all', key: 'all-results', label: `See all results for “${term.value}”` },
    ]
  }
  return [
    ...recent.value.map((value): Row => ({ kind: 'recent', key: `recent-${value}`, term: value })),
    ...quickLinks.map((link): Row => ({ kind: 'quick', key: `quick-${link.to}`, ...link })),
  ]
})

function cancelPending() {
  if (timer) clearTimeout(timer)
  timer = null
  requestId += 1
}

watch(query, (value) => {
  cancelPending()
  active.value = -1
  const value$ = value.trim()
  // One character is a legitimate query for Japanese aliases (三教, 二教) and
  // for short English technique names, so the only thing to block is empty.
  if (!value$) {
    results.value = []
    loading.value = false
    return
  }

  loading.value = true
  const id = requestId
  timer = setTimeout(async () => {
    try {
      const response = await api<SearchResponse>('/v1/search', {
        query: { q: value$, page: 1, per_page: 8 },
      })
      if (id === requestId) results.value = response.results || []
    } catch {
      if (id === requestId) results.value = []
    } finally {
      if (id === requestId) loading.value = false
    }
  }, 110)
})

watch(isOpen, async (open) => {
  if (open) {
    hydrate()
    cancelPending()
    query.value = ''
    results.value = []
    loading.value = false
    active.value = -1
    if (typeof document !== 'undefined') {
      previousOverflow = document.body.style.overflow
      document.body.style.overflow = 'hidden'
    }
    await nextTick()
    inputEl.value?.focus()
  } else {
    cancelPending()
    loading.value = false
    if (typeof document !== 'undefined') document.body.style.overflow = previousOverflow
  }
})

function runRow(row?: Row) {
  if (!row) return
  if (row.kind === 'recent') {
    query.value = row.term
    nextTick(() => inputEl.value?.focus())
    return
  }

  if (row.kind === 'result') {
    if (term.value) remember(term.value)
    close()
    router.push(`/techniques/${row.hit.slug}`)
    return
  }

  if (row.kind === 'quick') {
    close()
    router.push(row.to)
    return
  }

  if (term.value) remember(term.value)
  close()
  router.push({ path: '/search', query: term.value ? { q: term.value } : {} })
}

function onKeydown(event: KeyboardEvent) {
  if (event.key === 'ArrowDown') {
    event.preventDefault()
    if (rows.value.length) active.value = (active.value + 1) % rows.value.length
  } else if (event.key === 'ArrowUp') {
    event.preventDefault()
    if (rows.value.length) active.value = active.value <= 0 ? rows.value.length - 1 : active.value - 1
  } else if (event.key === 'Enter') {
    event.preventDefault()
    runRow(rows.value[active.value >= 0 ? active.value : 0])
  } else if (event.key === 'Escape') {
    event.preventDefault()
    close()
  } else if (event.key === 'Tab' && dialogEl.value) {
    const focusable = Array.from(dialogEl.value.querySelectorAll<HTMLElement>(
      'input, button:not([disabled]), [href], [tabindex]:not([tabindex="-1"])',
    ))
    if (!focusable.length) return
    const first = focusable[0]!
    const last = focusable[focusable.length - 1]!
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault()
      last.focus()
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault()
      first.focus()
    }
  }
}

onMounted(hydrate)
onBeforeUnmount(() => {
  cancelPending()
  if (typeof document !== 'undefined' && isOpen.value) document.body.style.overflow = previousOverflow
})
</script>

<template>
  <Teleport to="body">
    <Transition name="rs-search">
      <div v-if="isOpen" class="fixed inset-0 z-[100] flex items-start justify-center px-3 pt-[8vh] sm:px-4 sm:pt-[11vh]" @keydown="onKeydown">
        <div class="absolute inset-0 bg-ink-900/40 backdrop-blur-sm dark:bg-slate-950/75" aria-hidden="true" @click="close()" />

        <div
          ref="dialogEl"
          class="rs-search-dialog relative w-full max-w-2xl overflow-hidden rounded-2xl border border-ink-200 bg-white shadow-float dark:bg-ink-100"
          role="dialog"
          aria-modal="true"
          aria-label="Search RollSense"
        >
          <div class="flex items-center gap-3 border-b border-ink-100 px-4 py-3.5">
            <Search class="shrink-0 text-brand-500" :size="20" />
            <input
              ref="inputEl"
              v-model="query"
              type="text"
              role="combobox"
              aria-label="Search techniques and aliases"
              aria-controls="rs-search-results"
              :aria-expanded="rows.length > 0"
              autocomplete="off"
              spellcheck="false"
              placeholder="Search techniques, aliases, or jump to a page…"
              class="min-w-0 flex-1 bg-transparent text-base text-ink-900 placeholder:text-ink-400 focus:outline-none"
            />
            <LoaderCircle v-if="loading" :size="17" class="shrink-0 animate-spin text-brand-500" />
            <button
              v-else-if="query"
              class="shrink-0 rounded-md p-1 text-ink-400 transition hover:bg-ink-100 hover:text-ink-700"
              aria-label="Clear search"
              @click="query = ''; inputEl?.focus()"
            >
              <X :size="16" />
            </button>
            <kbd class="hidden shrink-0 rounded-md border border-ink-200 bg-ink-50 px-1.5 py-0.5 text-[10px] font-semibold text-ink-500 sm:block">ESC</kbd>
          </div>

          <div id="rs-search-results" class="thin-scroll max-h-[min(60vh,520px)] overflow-y-auto py-2" role="listbox">
            <div v-if="loading && !rows.length" class="flex items-center justify-center gap-2 px-4 py-12 text-sm text-ink-500">
              <LoaderCircle :size="16" class="animate-spin" /> Searching aliases…
            </div>

            <template v-else-if="rows.length">
              <p v-if="term.length < 2 && recent.length" class="px-4 pb-1 pt-2 text-[10px] font-bold uppercase tracking-widest text-ink-400">Recent searches</p>

              <template v-for="(row, index) in rows" :key="row.key">
                <div v-if="row.kind === 'quick' && index === recent.length" class="mx-4 my-2 border-t border-ink-100" />
                <p v-if="row.kind === 'quick' && index === recent.length" class="px-4 pb-1 pt-2 text-[10px] font-bold uppercase tracking-widest text-ink-400">Quick links</p>

                <div
                  role="option"
                  :aria-selected="active === index"
                  class="mx-2 flex cursor-pointer items-center gap-3 rounded-xl px-3 py-2.5 transition"
                  :class="active === index ? 'bg-brand-50 dark:bg-brand-50' : 'hover:bg-ink-50'"
                  @mousemove="active = index"
                  @click="runRow(row)"
                >
                  <template v-if="row.kind === 'recent'">
                    <Clock3 :size="16" class="shrink-0 text-ink-400" />
                    <span class="min-w-0 flex-1 truncate text-sm font-medium text-ink-800">{{ row.term }}</span>
                    <button
                      class="rounded-md p-1 text-ink-400 transition hover:bg-ink-100 hover:text-ink-700"
                      aria-label="Remove recent search"
                      @click.stop="remove(row.term)"
                    >
                      <X :size="13" />
                    </button>
                  </template>

                  <template v-else-if="row.kind === 'result'">
                    <span class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-50 text-xs font-bold text-brand-700">
                      {{ row.hit.name.charAt(0) }}
                    </span>
                    <span class="min-w-0 flex-1">
                      <span class="block truncate text-sm font-semibold text-ink-800">{{ row.hit.name }}</span>
                      <span class="block truncate text-xs text-ink-400">
                        {{ row.hit.matched_alias ? `matched “${row.hit.matched_alias}” · ` : '' }}{{ (row.hit.styles || []).slice(0, 2).join(' · ') || (row.hit.mechanics || []).slice(0, 2).map(humanize).join(' · ') || 'Reviewed technique' }}
                      </span>
                    </span>
                    <span v-if="row.hit.min_belt" class="badge bg-ink-100 text-ink-500">{{ row.hit.min_belt }}</span>
                    <CornerDownLeft v-if="active === index" :size="14" class="shrink-0 text-brand-500" />
                  </template>

                  <template v-else-if="row.kind === 'quick'">
                    <span class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-ink-100 text-ink-600">
                      <component :is="row.icon" :size="16" />
                    </span>
                    <span class="min-w-0 flex-1">
                      <span class="block text-sm font-semibold text-ink-800">{{ row.label }}</span>
                      <span class="block truncate text-xs text-ink-400">{{ row.hint }}</span>
                    </span>
                    <ArrowRight :size="14" class="shrink-0 text-ink-300" />
                  </template>

                  <template v-else>
                    <span class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-50 text-brand-700"><Search :size="15" /></span>
                    <span class="min-w-0 flex-1 truncate text-sm font-semibold text-brand-700">{{ row.label }}</span>
                    <CornerDownLeft :size="14" class="shrink-0 text-brand-500" />
                  </template>
                </div>
              </template>
            </template>

            <div v-else class="px-4 py-12 text-center">
              <SearchX :size="28" class="mx-auto text-ink-300" />
              <p class="mt-3 text-sm font-semibold text-ink-700">No matches for “{{ term }}”</p>
              <p class="mt-1 text-xs text-ink-500">Try a shorter name or an alias such as “keylock”.</p>
            </div>
          </div>

          <div class="flex items-center justify-between gap-3 border-t border-ink-100 bg-ink-50 px-4 py-2.5 text-[11px] text-ink-500">
            <span class="flex items-center gap-3">
              <span class="inline-flex items-center gap-1"><kbd class="rs-kbd">↑</kbd><kbd class="rs-kbd">↓</kbd> navigate</span>
              <span class="inline-flex items-center gap-1"><kbd class="rs-kbd">↵</kbd> open</span>
            </span>
            <button
              v-if="recent.length && term.length < 2"
              class="font-semibold text-ink-500 transition hover:text-brand-700"
              @click="clear()"
            >
              Clear recent
            </button>
            <span v-else class="hidden sm:inline">Alias-aware · instant results</span>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.rs-kbd {
  display: inline-flex;
  min-width: 18px;
  justify-content: center;
  border-radius: 4px;
  border: 1px solid rgb(var(--ink-200));
  background: rgb(var(--ink-100));
  padding: 1px 3px;
  font-size: 10px;
  font-weight: 600;
}

.rs-search-enter-active,
.rs-search-leave-active {
  transition: opacity 160ms ease;
}

.rs-search-enter-from,
.rs-search-leave-to {
  opacity: 0;
}

.rs-search-enter-active .rs-search-dialog,
.rs-search-leave-active .rs-search-dialog {
  transition: transform 160ms ease;
}

.rs-search-enter-from .rs-search-dialog,
.rs-search-leave-to .rs-search-dialog {
  transform: translateY(-8px) scale(0.985);
}
</style>
