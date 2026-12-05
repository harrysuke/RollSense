<script setup lang="ts">
import {
  ArrowRight,
  BookOpenText,
  CircleCheck,
  GitBranch,
  Languages,
  PlayCircle,
  ShieldCheck,
  Sparkles,
} from 'lucide-vue-next'
import type { SearchResponse, SearchHit } from '~/composables/useApi'

useHead({ title: 'Submission grappling, mapped' })

const { data: stats } = await useApiFetch<Record<string, number>>('/v1/stats', { default: () => ({}) })
const { data: catalogue } = await useApiFetch<{ techniques: Array<SearchHit & { difficulty?: string }> }>(
  '/v1/techniques?limit=8',
  { default: () => ({ techniques: [] }) },
)

const featured = computed(() => catalogue.value?.techniques?.slice(0, 8) || [])

const ideas = [
  { label: 'Juji gatame', q: 'juji gatame', hint: 'Japanese judo alias' },
  { label: 'Keylock', q: 'keylock', hint: 'Americana synonym' },
  { label: 'Scissor sweep', q: 'scissor sweep', hint: 'Guard sweep' },
  { label: 'Armabar', q: 'armabar', hint: 'Spelling tolerant' },
]

const pillars = [
  {
    icon: GitBranch,
    title: 'Typed transition graph',
    body: 'Every edge records how a position changes — sweep, pass, escape, takedown or submission — so you can follow a route, not just read a list.',
    accent: 'bg-brand-50 text-brand-700',
  },
  {
    icon: Languages,
    title: 'Alias-aware search',
    body: 'Search by English, Portuguese or Japanese names. Synonyms and bounded typo tolerance get you to the same reviewed technique.',
    accent: 'bg-emerald-50 text-emerald-700',
  },
  {
    icon: ShieldCheck,
    title: 'Review-gated data',
    body: 'Scraped and community claims remain untrusted until a moderator promotes them into the canonical record with provenance retained.',
    accent: 'bg-amber-50 text-amber-700',
  },
  {
    icon: PlayCircle,
    title: 'Lazy video references',
    body: 'Video embeds stay facades until you choose to play. Only reviewed, attributed references appear on a technique page.',
    accent: 'bg-violet-50 text-violet-700',
  },
]
</script>

<template>
  <div>
    <HeroCarousel />

    <section class="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
      <div class="grid gap-10 lg:grid-cols-[1.15fr_1fr] lg:items-center">
        <div>
          <span class="inline-flex items-center gap-2 rounded-full border border-brand-200 bg-brand-50 px-3 py-1 text-xs font-bold uppercase tracking-wider text-brand-700">
            <Sparkles :size="14" /> Curated blue-belt syllabus
          </span>
          <h2 class="mt-5 font-display text-3xl font-extrabold leading-[1.12] tracking-tight text-ink-900 sm:text-4xl">
            Understand grappling as a <span class="text-brand-600">connected map</span>.
          </h2>
          <p class="mt-4 max-w-xl text-base leading-7 text-ink-600">
            RollSense connects techniques, positions and transitions in one reviewed knowledge graph. Find a technique by any of its names, then see where it actually leads on the mat.
          </p>
          <div class="mt-7 max-w-xl">
            <SearchBox size="lg" autofocus />
          </div>
          <div class="mt-4 flex flex-wrap items-center gap-2 text-xs">
            <span class="font-semibold text-ink-400">Try</span>
            <NuxtLink
              v-for="idea in ideas"
              :key="idea.q"
              :to="{ path: '/search', query: { q: idea.q } }"
              class="chip hover:border-brand-300 hover:bg-brand-50 hover:text-brand-700"
              :title="idea.hint"
            >
              {{ idea.label }}
            </NuxtLink>
          </div>
        </div>

        <dl class="grid grid-cols-2 gap-3 lg:grid-cols-2">
          <div v-for="item in [
            { label: 'Techniques', value: stats?.techniques ?? '—' },
            { label: 'Positions', value: stats?.positions ?? '—' },
            { label: 'Typed edges', value: stats?.transitions ?? '—' },
            { label: 'Aliases', value: stats?.aliases ?? '—' },
          ]" :key="item.label" class="rounded-2xl border border-ink-200 bg-white px-4 py-3.5 shadow-card">
            <dt class="text-[11px] font-bold uppercase tracking-wider text-ink-400">{{ item.label }}</dt>
            <dd class="mt-1 font-display text-2xl font-extrabold text-ink-900">{{ item.value }}</dd>
          </div>
        </dl>
      </div>
    </section>

    <section class="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Explore</p>
          <h2 class="section-title mt-2">Three ways into the graph</h2>
        </div>
        <NuxtLink to="/techniques" class="btn-secondary">
          Browse all techniques <ArrowRight :size="15" />
        </NuxtLink>
      </div>

      <div class="mt-8 grid gap-4 md:grid-cols-3">
        <NuxtLink to="/search" class="card card-hover group p-6">
          <span class="grid h-11 w-11 place-items-center rounded-xl bg-brand-50 text-brand-700"><BookOpenText :size="21" /></span>
          <h3 class="mt-5 font-display text-xl font-bold text-ink-900">Search by what you know</h3>
          <p class="mt-2 text-sm leading-6 text-ink-500">Canonical names, regional aliases, synonyms and common misspellings all resolve to one record.</p>
          <span class="mt-5 inline-flex items-center gap-1.5 text-sm font-semibold text-brand-700">Open search <ArrowRight :size="15" class="transition group-hover:translate-x-1" /></span>
        </NuxtLink>
        <NuxtLink to="/explore" class="card card-hover group p-6">
          <span class="grid h-11 w-11 place-items-center rounded-xl bg-emerald-50 text-emerald-700"><GitBranch :size="21" /></span>
          <h3 class="mt-5 font-display text-xl font-bold text-ink-900">Trace a route</h3>
          <p class="mt-2 text-sm leading-6 text-ink-500">Start from a position, filter by transition type, and follow the edges to a finish or a safe recovery.</p>
          <span class="mt-5 inline-flex items-center gap-1.5 text-sm font-semibold text-emerald-700">Open explorer <ArrowRight :size="15" class="transition group-hover:translate-x-1" /></span>
        </NuxtLink>
        <NuxtLink to="/positions" class="card card-hover group p-6">
          <span class="grid h-11 w-11 place-items-center rounded-xl bg-amber-50 text-amber-700"><CircleCheck :size="21" /></span>
          <h3 class="mt-5 font-display text-xl font-bold text-ink-900">Learn the map</h3>
          <p class="mt-2 text-sm leading-6 text-ink-500">Browse every guarded position with incoming and outgoing transition counts and verified aliases.</p>
          <span class="mt-5 inline-flex items-center gap-1.5 text-sm font-semibold text-amber-700">Open positions <ArrowRight :size="15" class="transition group-hover:translate-x-1" /></span>
        </NuxtLink>
      </div>
    </section>

    <section class="border-y border-ink-200 bg-white py-16">
      <div class="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div class="flex flex-wrap items-end justify-between gap-4">
          <div>
            <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Syllabus</p>
            <h2 class="section-title mt-2">Recently curated techniques</h2>
            <p class="mt-2 text-sm text-ink-500">A sample of the {{ stats?.techniques ?? '82' }} reviewed entries in the local catalogue.</p>
          </div>
        </div>
        <div class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <TechniqueCard v-for="hit in featured" :key="hit.id" :technique="hit" />
        </div>
      </div>
    </section>

    <section class="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <h2 class="section-title">How the data stays trustworthy</h2>
      <div class="mt-8 grid gap-4 sm:grid-cols-2">
        <div v-for="pillar in pillars" :key="pillar.title" class="card flex gap-4 p-5">
          <span class="grid h-10 w-10 shrink-0 place-items-center rounded-xl" :class="pillar.accent">
            <component :is="pillar.icon" :size="19" />
          </span>
          <div>
            <h3 class="font-display text-base font-bold text-ink-900">{{ pillar.title }}</h3>
            <p class="mt-1.5 text-sm leading-6 text-ink-600">{{ pillar.body }}</p>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>
