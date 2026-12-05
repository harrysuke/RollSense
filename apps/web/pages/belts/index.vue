<script setup lang="ts">
import { ArrowRight, Award, Info, Layers3 } from 'lucide-vue-next'
import type { SearchHit } from '~/composables/useApi'
import { beltColor } from '~/composables/format'

useHead({
  title: 'Techniques by belt',
  meta: [{ name: 'description', content: 'Browse the RollSense syllabus grouped by BJJ belt colour.' }],
})

interface BeltGroup {
  code: string
  order: number
  count: number
  techniques: SearchHit[]
}

const { data, pending, error } = await useApiFetch<{
  belts: BeltGroup[]
  total: number
  method: string
}>('/v1/belts?preview=6', {
  default: () => ({ belts: [], total: 0, method: '' }),
})

const meta: Record<string, { label: string; accent: string; description: string }> = {
  WHITE: {
    label: 'White belt',
    accent: 'bg-ink-300 dark:bg-ink-500',
    description: 'Fundamentals, escapes and the first reliable finishes.',
  },
  BLUE: {
    label: 'Blue belt',
    accent: 'bg-blue-500 dark:bg-blue-400',
    description: 'Core attacks and defenses with clearer positional sequencing.',
  },
  PURPLE: {
    label: 'Purple belt',
    accent: 'bg-purple-500 dark:bg-purple-400',
    description: 'Longer chains, advanced angles and tighter submission entries.',
  },
  BROWN: {
    label: 'Brown belt',
    accent: 'bg-amber-700 dark:bg-amber-500',
    description: 'Specialised variations that need stronger timing and control.',
  },
  BLACK: {
    label: 'Black belt',
    accent: 'bg-ink-800 dark:bg-zinc-200',
    description: 'High-risk or highly technical entries reserved for advanced practice.',
  },
  RED: {
    label: 'Red belt',
    accent: 'bg-red-700 dark:bg-red-500',
    description: 'Exceptional rank and distinction beyond the standard curriculum.',
  },
}

const visibleBelts = computed(() => (data.value?.belts || []).filter((belt) => belt.count > 0))
const info = (code: string) => meta[code] || { label: `${code} belt`, accent: 'bg-ink-300', description: '' }
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div class="max-w-3xl">
        <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Syllabus pathway</p>
        <h1 class="section-title mt-2">Techniques by belt colour</h1>
        <p class="mt-3 text-sm leading-7 text-ink-600">
          Every canonical technique is placed in one belt category so you can build a progression instead of a flat list.
          The grouping uses the strictest minimum belt across IBJJF Gi and No-Gi; techniques without an IBJJF rule set
          fall back to their strictest general, academy or ADCC requirement.
        </p>
      </div>
      <NuxtLink to="/techniques" class="btn-secondary">
        Open full catalogue <ArrowRight :size="15" />
      </NuxtLink>
    </div>

    <div class="mt-6 flex items-start gap-3 rounded-2xl border border-brand-200 bg-brand-50 px-4 py-3 text-sm text-brand-800 dark:border-indigo-200/30 dark:bg-indigo-950/40 dark:text-indigo-100">
      <Info :size="17" class="mt-0.5 shrink-0" />
      <p>
        <span class="font-semibold">How to read this:</span>
        {{ data?.method || 'Strictest minimum belt across IBJJF Gi and IBJJF No-Gi.' }}
        Training order always depends on your academy, coach and the rule set you are preparing for.
      </p>
    </div>

    <div v-if="error" class="card mt-6 border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">
      Could not load the belt syllabus. Please retry.
    </div>

    <template v-else>
      <div class="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        <NuxtLink
          v-for="belt in visibleBelts"
          :key="belt.code"
          :to="{ path: '/belts', hash: `#${belt.code.toLowerCase()}` }"
          class="card card-hover overflow-hidden p-5"
        >
          <span class="block h-1.5 w-12 rounded-full" :class="info(belt.code).accent" />
          <p class="mt-4 text-[11px] font-bold uppercase tracking-widest text-ink-400">{{ info(belt.code).label }}</p>
          <p class="mt-1 font-display text-3xl font-extrabold text-ink-900">{{ belt.count }}</p>
          <p class="mt-1 text-xs text-ink-500">techniques</p>
        </NuxtLink>
      </div>

      <p v-if="pending" class="mt-10 text-sm text-ink-500">Loading belt groups…</p>

      <section
        v-for="belt in visibleBelts"
        :id="belt.code.toLowerCase()"
        :key="belt.code"
        class="mt-12 scroll-mt-24"
      >
        <div class="flex flex-wrap items-end justify-between gap-4 border-b border-ink-200 pb-4">
          <div class="flex items-start gap-3">
            <span class="mt-1 grid h-10 w-10 shrink-0 place-items-center rounded-xl" :class="info(belt.code).accent">
              <Award :size="19" class="text-white dark:text-ink-900" />
            </span>
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <h2 class="font-display text-xl font-bold text-ink-900">{{ info(belt.code).label }}</h2>
                <span class="badge" :class="beltColor(belt.code)">{{ belt.count }} techniques</span>
              </div>
              <p class="mt-1 text-sm text-ink-500">{{ info(belt.code).description }}</p>
            </div>
          </div>
          <NuxtLink :to="{ path: '/techniques', query: { belt: belt.code } }" class="btn-secondary">
            View all {{ belt.count }} <ArrowRight :size="15" />
          </NuxtLink>
        </div>

        <div v-if="belt.techniques.length" class="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <TechniqueCard v-for="technique in belt.techniques" :key="technique.id" :technique="technique" />
        </div>
        <div v-else class="card mt-5 grid place-items-center px-6 py-10 text-center">
          <Layers3 :size="22" class="text-ink-300" />
          <p class="mt-3 text-sm text-ink-500">No techniques are assigned to this category yet.</p>
        </div>

        <NuxtLink
          v-if="belt.count > belt.techniques.length"
          :to="{ path: '/techniques', query: { belt: belt.code } }"
          class="mt-4 inline-flex items-center gap-1.5 text-sm font-semibold text-brand-700 hover:underline"
        >
          Show all {{ belt.count }} {{ info(belt.code).label.toLowerCase() }} techniques <ArrowRight :size="14" />
        </NuxtLink>
      </section>
    </template>
  </div>
</template>
