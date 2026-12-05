<script setup lang="ts">
import { ArrowRight, Search, Sparkles } from 'lucide-vue-next'
import { humanize } from '~/composables/format'

useHead({ title: 'Positions' })

const route = useRoute()
const router = useRouter()
const q = computed(() => typeof route.query.q === 'string' ? route.query.q : '')
const category = computed(() => typeof route.query.category === 'string' ? route.query.category : '')

const endpoint = computed(() => {
  const params = new URLSearchParams({ limit: '100' })
  if (q.value) params.set('q', q.value)
  if (category.value) params.set('category', category.value)
  return `/v1/positions?${params.toString()}`
})
const { data, pending, error } = await useApiFetch<{ positions: Array<{
  id: string; slug: string; name: string; category: string; context: string
  description: string; aliases: Array<{ text: string; language: string; style: string }>
  transition_counts: { in: number; out: number }
}> }>(endpoint, { watch: [endpoint], default: () => ({ positions: [] }) })

const categories = ['GUARD', 'OPEN_GUARD', 'HALF_GUARD', 'SIDE_CONTROL', 'MOUNT', 'BACK', 'TURTLE', 'STANDING', 'CLINCH', 'SUBMISSION', 'BREAKDOWN', 'SCRAMBLE', 'FLOOR', 'OTHER']

function set(key: string, value: string) {
  router.push({ query: { ...route.query, [key]: value || undefined } })
}
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
    <p class="text-xs font-bold uppercase tracking-widest text-brand-600">The map</p>
    <div class="mt-2 flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="section-title">Positions</h1>
        <p class="mt-2 max-w-2xl text-sm text-ink-500">
          Guarded states in the transition graph. Counts show how many reviewed techniques enter and leave each position.
        </p>
      </div>
      <form class="w-full max-w-xs" @submit.prevent="set('q', ($event.target as HTMLFormElement).querySelector('input')?.value || '')">
        <div class="relative">
          <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-ink-400" :size="15" />
          <input class="input pl-9" :value="q" placeholder="Filter positions…" aria-label="Filter positions" />
        </div>
      </form>
    </div>

    <div class="mt-6 flex flex-wrap gap-1.5">
      <button class="chip" :class="!category ? 'chip-active' : ''" @click="set('category', '')">All</button>
      <button
        v-for="option in categories"
        :key="option"
        class="chip"
        :class="category === option ? 'chip-active' : ''"
        @click="set('category', option)"
      >{{ humanize(option) }}</button>
    </div>

    <p class="mt-5 text-sm text-ink-500">
      <span v-if="pending">Loading positions…</span>
      <span v-else><strong class="font-bold text-ink-800">{{ data?.positions?.length || 0 }}</strong> positions</span>
    </p>

    <div v-if="error" class="card mt-4 border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">Could not load positions.</div>
    <div v-else-if="!pending && !data?.positions?.length" class="card mt-4 grid place-items-center px-6 py-16 text-center">
      <Sparkles :size="28" class="text-ink-300" />
      <p class="mt-4 text-sm text-ink-500">No positions match this view.</p>
    </div>
    <div v-else class="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <NuxtLink
        v-for="position in data?.positions"
        :key="position.id"
        :to="`/positions/${position.slug}`"
        class="card card-hover group flex flex-col p-5"
      >
        <div class="flex items-start justify-between gap-3">
          <span class="grid h-10 w-10 place-items-center rounded-xl bg-emerald-50 font-display text-base font-extrabold text-emerald-700">
            {{ position.name.charAt(0) }}
          </span>
          <span class="badge border border-ink-200 bg-ink-50 text-ink-600">{{ humanize(position.category) }}</span>
        </div>
        <h2 class="mt-4 font-display text-lg font-bold text-ink-900 group-hover:text-brand-700">{{ position.name }}</h2>
        <p class="mt-1 line-clamp-2 text-sm leading-6 text-ink-500">{{ position.description || 'A guarded state in the transition graph.' }}</p>
        <div class="mt-4 flex items-center gap-3 text-[11px] font-semibold text-ink-500">
          <span>{{ position.transition_counts.in }} in</span>
          <span>{{ position.transition_counts.out }} out</span>
          <span class="badge bg-brand-50 text-brand-700">{{ position.context }}</span>
          <ArrowRight :size="15" class="ml-auto text-ink-300 group-hover:text-brand-600" />
        </div>
      </NuxtLink>
    </div>
  </div>
</template>
