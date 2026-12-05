<script setup lang="ts">
import { ArrowLeft, ArrowRight, GitBranch, Languages, MapPin } from 'lucide-vue-next'
import { humanize, typeColor } from '~/composables/format'

const route = useRoute()
const slug = computed(() => String(route.params.slug || ''))
const direction = ref<'out' | 'in'>('out')

const { data: position, error, pending } = await useApiFetch<any>(
  () => `/v1/positions/${encodeURIComponent(slug.value)}`,
  { default: () => null },
)
const { data: transitions, refresh } = await useApiFetch<{ transitions: Array<{
  id: string; type: string; technique: string; technique_slug: string; from: string; to: string
}> }>(
  () => `/v1/positions/${encodeURIComponent(slug.value)}/transitions?direction=${direction.value}&limit=100`,
  { default: () => ({ transitions: [] }) },
)

watch(direction, () => refresh())
useHead({ title: () => position.value?.name || 'Position' })

const aliasGroups = computed(() => {
  const grouped: Record<string, string[]> = {}
  for (const alias of position.value?.aliases || []) (grouped[alias.language] ||= []).push(alias.text)
  return grouped
})
</script>

<template>
  <div class="mx-auto max-w-5xl px-4 py-8 sm:px-6 lg:px-8">
    <NuxtLink to="/positions" class="inline-flex items-center gap-1.5 text-sm font-semibold text-ink-500 hover:text-brand-700">
      <ArrowLeft :size="15" /> All positions
    </NuxtLink>

    <div v-if="error || (!pending && !position)" class="card mt-6 grid place-items-center px-6 py-16 text-center">
      <MapPin :size="28" class="text-amber-500" />
      <h1 class="mt-4 font-display text-xl font-bold text-ink-900">Position not found</h1>
      <NuxtLink to="/positions" class="btn-primary mt-5">Browse positions</NuxtLink>
    </div>

    <template v-else-if="position">
      <div class="card mt-6 overflow-hidden">
        <div class="border-b border-ink-100 bg-gradient-to-br from-emerald-50 via-ink-50 to-brand-50 px-6 py-8">
          <div class="flex flex-wrap items-start justify-between gap-4">
            <div>
              <div class="flex flex-wrap gap-1.5">
                <span class="badge bg-emerald-600 text-white">{{ humanize(position.category) }}</span>
                <span class="badge border border-ink-200 bg-white text-ink-600">{{ position.context }}</span>
              </div>
              <h1 class="mt-4 font-display text-3xl font-extrabold tracking-tight text-ink-900">{{ position.name }}</h1>
              <p class="mt-3 max-w-2xl text-sm leading-7 text-ink-600">{{ position.description || 'A guarded state in the RollSense transition graph.' }}</p>
            </div>
            <div class="flex flex-col gap-2">
              <NuxtLink :to="`/explore?from=${position.slug}`" class="btn-primary">
                <GitBranch :size="15" /> Explore from here
              </NuxtLink>
              <NuxtLink :to="`/search?from=${position.slug}`" class="btn-secondary">
                Find techniques from here <ArrowRight :size="15" />
              </NuxtLink>
            </div>
          </div>
        </div>

        <div class="grid gap-0 md:grid-cols-[1fr_260px]">
          <div class="px-6 py-7">
            <h2 class="font-display text-lg font-bold text-ink-900">Reviewed transitions</h2>
            <div class="mt-4 flex gap-1 rounded-xl bg-ink-100 p-1">
              <button
                v-for="option in (['out', 'in'] as const)"
                :key="option"
                class="flex-1 rounded-lg px-3 py-2 text-sm font-semibold transition"
                :class="direction === option ? 'bg-white text-brand-700 shadow-sm dark:bg-slate-600 dark:text-white' : 'text-ink-500'"
                @click="direction = option"
              >
                {{ option === 'out' ? 'Leaving' : 'Entering' }} ({{ option === 'out' ? position.transition_counts.out : position.transition_counts.in }})
              </button>
            </div>

            <div v-if="transitions?.transitions?.length" class="mt-4 divide-y divide-ink-100 overflow-hidden rounded-xl border border-ink-200">
              <div v-for="tr in transitions.transitions" :key="tr.id" class="flex flex-wrap items-center gap-2 px-4 py-3">
                <NuxtLink :to="`/techniques/${tr.technique_slug}`" class="text-sm font-bold text-ink-800 hover:text-brand-700">{{ tr.technique }}</NuxtLink>
                <span class="badge border" :class="typeColor(tr.type)">{{ humanize(tr.type) }}</span>
                <span class="ml-auto text-xs text-ink-500">
                  <NuxtLink :to="`/positions/${tr.from}`" class="hover:text-brand-700">{{ humanize(tr.from.replace(/-/g, ' ')) }}</NuxtLink>
                  →
                  <NuxtLink :to="`/positions/${tr.to}`" class="hover:text-brand-700">{{ humanize(tr.to.replace(/-/g, ' ')) }}</NuxtLink>
                </span>
              </div>
            </div>
            <p v-else class="mt-4 rounded-xl border border-dashed border-ink-200 px-4 py-8 text-center text-sm text-ink-500">
              No {{ direction === 'out' ? 'leaving' : 'entering' }} transitions have been reviewed for this position.
            </p>
          </div>

          <aside class="space-y-5 border-t border-ink-100 bg-ink-50/40 px-6 py-7 md:border-l md:border-t-0">
            <div>
              <h2 class="flex items-center gap-2 font-display text-base font-bold text-ink-900"><Languages :size="16" class="text-brand-600" /> Aliases</h2>
              <div v-for="(texts, language) in aliasGroups" :key="language" class="mt-3">
                <p class="text-[11px] font-bold uppercase tracking-wider text-ink-400">{{ language }}</p>
                <p class="mt-1 text-sm text-ink-700">{{ texts.join(' · ') }}</p>
              </div>
              <p v-if="!Object.keys(aliasGroups).length" class="mt-2 text-sm text-ink-500">No aliases recorded.</p>
            </div>
            <div class="rounded-xl border border-ink-200 bg-white p-4">
              <p class="text-[11px] font-bold uppercase tracking-wider text-ink-400">Last reviewed</p>
              <p class="mt-1 text-xs text-ink-600">{{ position.updated_at }}</p>
            </div>
          </aside>
        </div>
      </div>
    </template>

    <div v-else class="card mt-6 grid h-56 place-items-center text-sm text-ink-400">Loading position…</div>
  </div>
</template>
