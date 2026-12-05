<script setup lang="ts">
import { Search, CornerDownLeft, LoaderCircle, X } from 'lucide-vue-next'
import type { SearchHit } from '~/composables/useApi'

const props = withDefaults(defineProps<{
  initialQuery?: string
  size?: 'md' | 'lg'
  autofocus?: boolean
}>(), { initialQuery: '', size: 'md', autofocus: false })

const router = useRouter()
const api = useApi()
const query = ref(props.initialQuery)
const suggestions = ref<SearchHit[]>([])
const open = ref(false)
const loading = ref(false)
const active = ref(-1)
const inputEl = ref<HTMLInputElement | null>(null)
let timer: ReturnType<typeof setTimeout> | null = null

watch(() => props.initialQuery, (value) => { query.value = value })

async function loadSuggestions() {
  const value = query.value.trim()
  if (value.length < 2) {
    suggestions.value = []
    loading.value = false
    return
  }
  loading.value = true
  try {
    const response = await api<{ results: SearchHit[] }>('/v1/search/suggest', { query: { q: value, limit: 7 } })
    suggestions.value = response.results
    active.value = -1
  } catch {
    suggestions.value = []
  } finally {
    loading.value = false
  }
}

function onInput() {
  open.value = true
  if (timer) clearTimeout(timer)
  timer = setTimeout(loadSuggestions, 120)
}

function go(slug?: string) {
  open.value = false
  const value = query.value.trim()
  if (slug) router.push(`/techniques/${slug}`)
  else if (value) router.push({ path: '/search', query: { q: value } })
  else router.push('/search')
}

function onKeydown(event: KeyboardEvent) {
  if (event.key === 'ArrowDown') {
    event.preventDefault()
    active.value = Math.min(active.value + 1, suggestions.value.length - 1)
  } else if (event.key === 'ArrowUp') {
    event.preventDefault()
    active.value = Math.max(active.value - 1, -1)
  } else if (event.key === 'Enter') {
    event.preventDefault()
    go(active.value >= 0 ? suggestions.value[active.value]?.slug : undefined)
  } else if (event.key === 'Escape') {
    open.value = false
  }
}

onMounted(() => {
  // preventScroll keeps the keyboard cursor without jumping past the hero carousel.
  if (props.autofocus) inputEl.value?.focus({ preventScroll: true })
  if (query.value.length >= 2) loadSuggestions()
})

onBeforeUnmount(() => { if (timer) clearTimeout(timer) })
</script>

<template>
  <div class="relative w-full">
    <form class="relative" @submit.prevent="go()">
      <Search class="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-ink-400" :size="props.size === 'lg' ? 20 : 17" />
      <input
        ref="inputEl"
        v-model="query"
        :class="props.size === 'lg' ? 'h-14 pl-12 pr-28 text-base' : 'h-11 pl-11 pr-24 text-sm'"
        class="input shadow-sm"
        placeholder="Try “juji gatame”, “armabar”, or “scissor sweep”"
        aria-label="Search techniques and aliases"
        autocomplete="off"
        @input="onInput"
        @focus="open = true"
        @keydown="onKeydown"
      />
      <button
        v-if="query"
        type="button"
        class="absolute right-20 top-1/2 -translate-y-1/2 rounded-md p-1 text-ink-400 hover:bg-ink-100"
        aria-label="Clear search"
        @click="query = ''; suggestions = []; open = false; inputEl?.focus()"
      >
        <X :size="15" />
      </button>
      <button type="submit" :class="['btn-primary absolute right-1.5 top-1/2 -translate-y-1/2', props.size === 'lg' ? 'h-11 px-5' : 'h-8 px-3 text-xs']">
        Search <CornerDownLeft v-if="props.size === 'lg'" :size="13" class="opacity-70" />
      </button>
    </form>

    <div v-if="open && query.trim().length >= 2" class="absolute inset-x-0 top-full z-30 mt-2 overflow-hidden rounded-2xl border border-ink-200 bg-white shadow-float">
      <div v-if="loading" class="flex items-center gap-2 px-4 py-3 text-sm text-ink-500">
        <LoaderCircle :size="15" class="animate-spin" /> Searching aliases…
      </div>
      <template v-else-if="suggestions.length">
        <button
          v-for="(hit, index) in suggestions"
          :key="hit.id"
          class="flex w-full items-center gap-3 px-4 py-2.5 text-left transition"
          :class="active === index ? 'bg-brand-50' : 'hover:bg-ink-50'"
          @mouseenter="active = index"
          @click="go(hit.slug)"
        >
          <span class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-brand-50 text-xs font-bold text-brand-700">
            {{ hit.name.charAt(0) }}
          </span>
          <span class="min-w-0 flex-1">
            <span class="block truncate text-sm font-semibold text-ink-800">{{ hit.name }}</span>
            <span class="block truncate text-xs text-ink-400">
              {{ hit.matched_alias ? `matched “${hit.matched_alias}” · ` : '' }}{{ (hit.styles || []).join(' · ') }}
            </span>
          </span>
          <CornerDownLeft v-if="active === index" :size="13" class="text-brand-500" />
        </button>
        <button class="w-full border-t border-ink-100 bg-ink-50 px-4 py-2.5 text-left text-xs font-semibold text-brand-700 hover:bg-brand-50" @click="go()">
          See all results for “{{ query }}”
        </button>
      </template>
      <div v-else class="px-4 py-4 text-sm text-ink-500">
        No matches. Try a shorter name or an alias such as “keylock”.
      </div>
    </div>
  </div>
</template>
