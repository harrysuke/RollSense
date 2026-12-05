<script setup lang="ts">
import {
  ArrowRight,
  BookOpenText,
  Award,
  Command,
  GitBranch,
  Heart,
  Languages,
  PlayCircle,
  ShieldCheck,
} from 'lucide-vue-next'
import { useSearchModal } from '~/composables/useSearchModal'

const { open: openSearch } = useSearchModal()
const year = new Date().getFullYear()

const exploreLinks = [
  { to: '/explore', label: 'Graph explorer' },
  { to: '/techniques', label: 'Techniques' },
  { to: '/positions', label: 'Positions' },
  { to: '/belts', label: 'Belt progression' },
]

const contributeLinks = [
  { to: '/contribute', label: 'Contribute a change' },
  { to: '/moderation', label: 'Review queue' },
  { to: '/search', label: 'Search aliases' },
  { to: '/techniques', label: 'Browse the catalogue' },
]

const rulesetLinks = [
  { label: 'IBJJF', tag: 'Gi' },
  { label: 'ADCC', tag: 'No-Gi' },
  { label: 'ACBJJ', tag: 'Gi' },
]

const trustPoints = [
  { icon: ShieldCheck, title: 'Human-reviewed records', body: 'Untrusted claims stay in the queue until a moderator promotes them.' },
  { icon: Languages, title: 'Alias-aware search', body: 'English, Portuguese and Japanese names resolve to one record.' },
  { icon: PlayCircle, title: 'Privacy-first video', body: 'Embeds load only after a click, through youtube-nocookie.com.' },
  { icon: Heart, title: 'Train safely', body: 'Reference material only. Learn live under qualified supervision.' },
]
</script>

<template>
  <footer class="mt-16 border-t border-ink-200 bg-white dark:bg-ink-100 lg:mt-20">
    <div class="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8 lg:py-14">
      <section class="relative overflow-hidden rounded-3xl border border-ink-200 bg-gradient-to-br from-brand-50 via-ink-50 to-emerald-50 px-6 py-8 sm:px-10 sm:py-10">
        <div class="pointer-events-none absolute -right-24 -top-24 h-64 w-64 rounded-full bg-brand-100/60 blur-3xl" aria-hidden="true" />
        <div class="pointer-events-none absolute -bottom-28 left-1/3 h-56 w-56 rounded-full bg-emerald-100/50 blur-3xl" aria-hidden="true" />

        <div class="relative flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between lg:gap-10">
          <div class="max-w-xl">
            <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Reviewed by humans</p>
            <h2 class="mt-2 font-display text-2xl font-extrabold tracking-tight text-ink-900 sm:text-3xl">Help keep the map honest.</h2>
            <p class="mt-2 text-sm leading-6 text-ink-600">
              Suggest a technique, an alias or a correction. Every submission is checked for provenance before it becomes canonical.
            </p>
          </div>
          <div class="grid shrink-0 gap-2 sm:grid-cols-2 lg:w-56 lg:grid-cols-1 xl:w-auto xl:grid-cols-2">
            <NuxtLink to="/contribute" class="btn-primary justify-center">
              Contribute a change <ArrowRight :size="15" />
            </NuxtLink>
            <NuxtLink to="/moderation" class="btn-secondary justify-center">Open review queue</NuxtLink>
          </div>
        </div>
      </section>

      <div class="mt-12 grid gap-10 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr] lg:gap-8 xl:gap-10">
        <div class="sm:col-span-2 lg:col-span-1">
          <NuxtLink to="/" class="inline-flex items-center gap-2.5">
            <span class="grid h-9 w-9 place-items-center overflow-hidden rounded-xl bg-brand-600 shadow-sm dark:bg-indigo-600">
              <img src="/favicon.svg" alt="" width="36" height="36" class="h-9 w-9" />
            </span>
            <span class="font-display text-lg font-extrabold tracking-tight text-ink-900">RollSense</span>
          </NuxtLink>
          <p class="mt-4 max-w-xs text-sm leading-6 text-ink-500">
            A reviewed, typed knowledge graph for submission grappling. Built for exploration, not instruction.
          </p>

          <p class="mt-5 inline-flex items-center gap-1.5 rounded-full border border-ink-200 bg-white px-3 py-1 text-[11px] font-semibold text-ink-600">
            <Heart :size="13" class="text-rose-500" /> Train safely, tap early.
          </p>
          <div class="mt-3 flex flex-wrap items-center gap-3 text-xs text-ink-400">
            <span class="inline-flex items-center gap-1.5">
              <span class="h-1.5 w-1.5 rounded-full bg-emerald-500" aria-hidden="true" /> Local demo build
            </span>
            <span class="inline-flex items-center gap-1.5"><BookOpenText :size="13" /> Nuxt 3 · FastAPI</span>
          </div>
        </div>

        <nav aria-label="Explore">
          <h3 class="text-[11px] font-bold uppercase tracking-widest text-ink-400">Explore</h3>
          <ul class="mt-4 space-y-2.5">
            <li v-for="link in exploreLinks" :key="link.to">
              <NuxtLink :to="link.to" class="text-sm text-ink-600 transition hover:text-brand-700">{{ link.label }}</NuxtLink>
            </li>
          </ul>
        </nav>

        <nav aria-label="Contribute">
          <h3 class="text-[11px] font-bold uppercase tracking-widest text-ink-400">Contribute</h3>
          <ul class="mt-4 space-y-2.5">
            <li v-for="link in contributeLinks" :key="`${link.to}-${link.label}`">
              <NuxtLink :to="link.to" class="text-sm text-ink-600 transition hover:text-brand-700">{{ link.label }}</NuxtLink>
            </li>
          </ul>
        </nav>

        <nav aria-label="Rulesets">
          <h3 class="text-[11px] font-bold uppercase tracking-widest text-ink-400">Rulesets</h3>
          <ul class="mt-4 space-y-2.5">
            <li v-for="ruleset in rulesetLinks" :key="ruleset.label">
              <NuxtLink to="/about" class="group inline-flex items-baseline gap-2 text-sm text-ink-600 transition hover:text-brand-700">
                <span class="font-medium">{{ ruleset.label }}</span>
                <span class="text-[10px] font-semibold uppercase tracking-wide text-ink-500 transition group-hover:text-brand-600">{{ ruleset.tag }}</span>
              </NuxtLink>
            </li>
            <li>
              <NuxtLink to="/about" class="inline-flex items-center gap-1.5 text-sm font-semibold text-brand-700 transition hover:text-brand-800">
                Compare rulesets <ArrowRight :size="13" />
              </NuxtLink>
            </li>
          </ul>
        </nav>
      </div>

      <div class="mt-12 grid gap-x-8 gap-y-6 border-t border-ink-200 pt-8 sm:grid-cols-2 lg:grid-cols-4">
        <div v-for="point in trustPoints" :key="point.title" class="flex gap-3">
          <span class="grid h-8 w-8 shrink-0 place-items-center rounded-lg border border-ink-200 bg-ink-50 text-brand-600">
            <component :is="point.icon" :size="15" />
          </span>
          <div>
            <p class="text-xs font-semibold text-ink-800">{{ point.title }}</p>
            <p class="mt-1 text-[11px] leading-5 text-ink-500">{{ point.body }}</p>
          </div>
        </div>
      </div>

      <div class="mt-10 flex flex-col gap-4 border-t border-ink-200 pt-6 text-xs text-ink-500 sm:flex-row sm:items-center sm:justify-between">
        <div class="flex flex-wrap items-center gap-x-4 gap-y-1">
          <p>© {{ year }} RollSense. A reviewed grappling knowledge graph.</p>
          <NuxtLink to="/about" class="font-semibold text-ink-600 transition hover:text-brand-700">About</NuxtLink>
        </div>
        <div class="flex flex-wrap items-center gap-x-4 gap-y-2">
          <button class="inline-flex items-center gap-1.5 font-semibold text-ink-600 transition hover:text-brand-700" @click="openSearch()">
            <Command :size="13" /> Search
            <kbd class="rounded border border-ink-200 bg-ink-50 px-1 py-0.5 text-[10px] font-semibold text-ink-400">⌘K</kbd>
          </button>
          <span class="inline-flex items-center gap-1.5"><GitBranch :size="13" /> Typed transitions</span>
          <span class="inline-flex items-center gap-1.5"><Award :size="13" /> Belt-aware syllabus</span>
        </div>
      </div>
    </div>
  </footer>
</template>
