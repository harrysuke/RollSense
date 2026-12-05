<script setup lang="ts">
import { BookOpenText, ChevronLeft, ChevronRight, Search } from 'lucide-vue-next'
import type { SearchHit } from '~/composables/useApi'

useHead({ title: 'Techniques' })

const route = useRoute()
const router = useRouter()
const limit = 24

const page = computed(() => Math.max(1, Number(route.query.page) || 1))
const style = computed(() => typeof route.query.style === 'string' ? route.query.style : '')
const mechanic = computed(() => typeof route.query.mechanic === 'string' ? route.query.mechanic : '')
const belt = computed(() => typeof route.query.belt === 'string' ? route.query.belt : '')
const context = computed(() => typeof route.query.context === 'string' ? route.query.context : '')
const q = computed(() => typeof route.query.q === 'string' ? route.query.q : '')

const endpoint = computed(() => {
  const params = new URLSearchParams({ limit: String(limit) })
  const offset = (page.value - 1) * limit
  if (offset) params.set('cursor', btoa(`offset:${offset}`))
  if (style.value) params.set('style', style.value)
  if (mechanic.value) params.set('mechanic', mechanic.value)
  if (belt.value) params.set('belt', belt.value)
  if (context.value) params.set('gi_or_nogi', context.value)
  if (q.value) params.set('q', q.value)
  return `/v1/techniques?${params.toString()}`
})

const { data, pending, error } = await useApiFetch<{ techniques: Array<SearchHit & { difficulty?: string }>; total: number; has_more: boolean }>(endpoint, {
  watch: [endpoint],
  default: () => ({ techniques: [], total: 0, has_more: false }),
})

function set(key: string, value: string) {
  router.push({ query: { ...route.query, [key]: value || undefined, page: undefined } })
}

const mechanicOptions = ['SUBMISSION', 'JOINT_LOCK', 'CHOKE', 'SWEEP', 'PASS', 'ESCAPE', 'TAKEDOWN', 'THROW', 'PIN', 'LEG_LOCK', 'CONTROL', 'CLINCH', 'STRIKE', 'PUNCH', 'KICK', 'KNEE', 'ELBOW']
const beltOptions = ['WHITE', 'BLUE', 'PURPLE', 'BROWN', 'BLACK']
const totalPages = computed(() => Math.max(1, Math.ceil((data.value?.total || 0) / limit)))
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
    <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Catalogue</p>
    <div class="mt-2 flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="section-title">Techniques</h1>
        <p class="mt-2 text-sm text-ink-500">Every entry in the canonical, reviewed syllabus. Filter by mechanic, style or belt category.</p>
      </div>
      <form class="w-full max-w-xs" @submit.prevent="set('q', ($event.target as HTMLFormElement).querySelector('input')?.value || '')">
        <div class="relative">
          <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-ink-400" :size="15" />
          <input class="input pl-9" :value="q" placeholder="Filter by name…" aria-label="Filter techniques by name" />
        </div>
      </form>
    </div>

    <div class="card mt-6 flex flex-wrap gap-4 p-4">
      <div class="min-w-[140px] flex-1">
        <label class="label">Style</label>
        <select class="input" :value="style" @change="set('style', ($event.target as HTMLSelectElement).value)">
          <option value="">All styles</option>
          <option v-for="option in ['BJJ', 'ANY', 'JUDO', 'SAMBO', 'CATCH', 'LUTA_LIVRE', 'KYOKUSHIN', 'MUAY_THAI', 'WRESTLING']" :key="option" :value="option">{{ option.replace('_', ' ') }}</option>
        </select>
      </div>
      <div class="min-w-[140px] flex-1">
        <label class="label">Mechanic</label>
        <select class="input" :value="mechanic" @change="set('mechanic', ($event.target as HTMLSelectElement).value)">
          <option value="">All mechanics</option>
          <option v-for="option in mechanicOptions" :key="option" :value="option">{{ option.replace('_', ' ') }}</option>
        </select>
      </div>
      <div class="min-w-[140px] flex-1">
        <label class="label">Belt category</label>
        <select class="input" :value="belt" @change="set('belt', ($event.target as HTMLSelectElement).value)">
          <option value="">Any category</option>
          <option v-for="option in beltOptions" :key="option" :value="option">{{ option }}</option>
        </select>
      </div>
      <div class="min-w-[140px] flex-1">
        <label class="label">Context</label>
        <select class="input" :value="context" @change="set('context', ($event.target as HTMLSelectElement).value)">
          <option value="">Gi and no-gi</option>
          <option value="GI">Gi</option>
          <option value="NOGI">No-gi</option>
          <option value="BOTH">Both</option>
        </select>
      </div>
    </div>

    <div class="mt-5 flex items-center justify-between text-sm text-ink-500">
      <p v-if="pending">Loading catalogue…</p>
      <p v-else><strong class="font-bold text-ink-800">{{ data?.total || 0 }}</strong> matching techniques</p>
      <p class="text-xs text-ink-400">Page {{ page }} of {{ totalPages }}</p>
    </div>

    <div v-if="error" class="card mt-4 border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">Could not load the catalogue.</div>
    <div v-else-if="!pending && !data?.techniques?.length" class="card mt-4 grid place-items-center px-6 py-16 text-center">
      <BookOpenText :size="30" class="text-ink-300" />
      <p class="mt-4 text-sm text-ink-500">No techniques match these filters.</p>
    </div>
    <div v-else class="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4" :class="pending ? 'opacity-60' : ''">
      <TechniqueCard v-for="hit in data?.techniques" :key="hit.id" :technique="hit" />
    </div>

    <div class="mt-8 flex items-center justify-center gap-3">
      <button class="btn-secondary" :disabled="page <= 1" @click="router.push({ query: { ...route.query, page: String(page - 1) } })">
        <ChevronLeft :size="15" /> Previous
      </button>
      <button class="btn-secondary" :disabled="!data?.has_more" @click="router.push({ query: { ...route.query, page: String(page + 1) } })">
        Next <ChevronRight :size="15" />
      </button>
    </div>
  </div>
</template>
