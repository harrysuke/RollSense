<script setup lang="ts">
import {
  ArrowRight,
  Award,
  BookOpenText,
  Check,
  GitBranch,
  Heart,
  Languages,
  Layers,
  MapPin,
  Scale,
  Search,
  ShieldCheck,
  Sparkles,
  Swords,
  Zap,
} from 'lucide-vue-next'

useHead({
  title: 'About',
  meta: [{
    name: 'description',
    content: 'RollSense is a reviewed grappling encyclopedia: techniques mapped across IBJJF Gi, IBJJF No-Gi, ADCC and ACBJJ Battle rulesets, with legality, provenance and belt requirements.',
  }],
})

interface Stats {
  techniques: number
  positions: number
  transitions: number
  aliases: number
  videos: number
  pending_review: number
}

interface Belt {
  code: string
  order: number
  count: number
}

const { data: stats } = await useApiFetch<Partial<Stats>>('/v1/stats', { default: () => ({}) })
const { data: beltData } = await useApiFetch<{ belts: Belt[]; total: number; method: string }>('/v1/belts', {
  default: () => ({ belts: [], total: 0, method: '' }),
})

const belts = computed(() => (beltData.value?.belts || []).filter((belt) => belt.code !== 'RED' || belt.count > 0))
const maxBelt = computed(() => Math.max(1, ...belts.value.map((belt) => belt.count)))

const ruleSets = [
  {
    code: 'IBJJF_GI',
    name: 'IBJJF Gi',
    tag: 'Gi · points',
    icon: Award,
    body: 'The gi competition standard: grips, cloth chokes and a belt-graded syllabus. Legality is recorded per technique with the strictest minimum belt across the IBJJF Gi ruleset.',
  },
  {
    code: 'IBJJF_NOGI',
    name: 'IBJJF No-Gi',
    tag: 'No-gi · points',
    icon: Sparkles,
    body: 'The same position map without the cloth. Grip-dependent attacks lose their anchors, so no-gi legality and belt requirements are tracked separately from the gi.',
  },
  {
    code: 'ADCC',
    name: 'ADCC',
    tag: 'No-gi · submission fighting',
    icon: ShieldCheck,
    body: 'A no-gi submission-fighting ruleset with its own points, penalties and a more permissive leg-lock environment. Each technique carries an ADCC-specific legality entry.',
  },
  {
    code: 'ACBJJ_BATTLE',
    name: 'ACBJJ Battle',
    tag: 'Strikes · grappling',
    icon: Swords,
    body: 'Battle Jiu-Jitsu permits punches, kicks, knees and elbows standing and on the ground, but never above the collarbone. Strikes are modelled alongside the grappling core.',
  },
]

const comparison = [
  {
    name: 'IBJJF Gi',
    format: 'Gi, points and advantages',
    strikes: 'Not permitted',
    legLocks: 'Restricted by belt, age and division',
  },
  {
    name: 'IBJJF No-Gi',
    format: 'No-gi, points and advantages',
    strikes: 'Not permitted',
    legLocks: 'Restricted by division and belt category',
  },
  {
    name: 'ADCC',
    format: 'No-gi, points and penalties',
    strikes: 'Not permitted',
    legLocks: 'Broader in advanced divisions; division-specific',
  },
  {
    name: 'ACBJJ Battle',
    format: 'Grappling with strikes',
    strikes: 'Permitted below the collarbone',
    legLocks: 'Governed by the ACBJJ ruleset',
  },
]

const families = [
  { icon: ShieldCheck, title: 'Submissions', body: 'Chokes, joint locks and leg locks, each linked to the position it finishes from.' },
  { icon: GitBranch, title: 'Sweeps and reversals', body: 'Guard sweeps that invert control, tagged by the positions they connect.' },
  { icon: Layers, title: 'Passes and pins', body: 'Guard passes, side control, mount and back control, with the transitions that follow.' },
  { icon: MapPin, title: 'Escapes and recoveries', body: 'Routes out of bad positions, including safe guards and standing resets.' },
  { icon: Zap, title: 'Takedowns and throws', body: 'Standing entries drawn from BJJ, judo, wrestling, sambo and luta livre.' },
  { icon: Swords, title: 'Strikes', body: 'ACBJJ Battle punches, kicks, knees and elbows, recorded with their legality notes.' },
  { icon: Languages, title: 'Names and aliases', body: 'English, Portuguese, Japanese and wrestling names, searchable with typo tolerance.' },
  { icon: Award, title: 'Belt categories', body: 'Every technique carries the strictest minimum belt derived from its rule sets.' },
]

const pipeline = [
  { title: 'Suggest', body: 'A contributor proposes a technique, alias, video or correction with a source.' },
  { title: 'Queue', body: 'The claim is stored as untrusted, with its author and provenance intact.' },
  { title: 'Review', body: 'A moderator approves or rejects it and records the decision rationale.' },
  { title: 'Promote', body: 'Approved records become canonical and the search index is refreshed.' },
]
</script>

<template>
  <div>
    <section class="relative overflow-hidden border-b border-ink-200 bg-white">
      <div class="pointer-events-none absolute -right-40 -top-48 h-[520px] w-[520px] rounded-full bg-brand-100/60 blur-3xl" aria-hidden="true" />
      <div class="pointer-events-none absolute -bottom-56 left-1/4 h-[420px] w-[420px] rounded-full bg-emerald-100/50 blur-3xl" aria-hidden="true" />

      <div class="relative mx-auto max-w-7xl px-4 pb-14 pt-14 sm:px-6 sm:pb-16 sm:pt-20 lg:px-8">
        <div class="max-w-3xl">
          <span class="inline-flex items-center gap-2 rounded-full border border-brand-200 bg-brand-50 px-3 py-1 text-xs font-bold uppercase tracking-wider text-brand-700">
            <BookOpenText :size="14" /> About RollSense
          </span>
          <h1 class="mt-6 font-display text-4xl font-extrabold leading-[1.08] tracking-tight text-ink-900 sm:text-5xl">
            A grappling encyclopedia, mapped by <span class="text-brand-600">ruleset</span>.
          </h1>
          <p class="mt-5 max-w-2xl text-base leading-8 text-ink-600 sm:text-lg">
            RollSense is a reviewed, typed encyclopedia of submission grappling. Every technique is placed in the
            position graph, tagged with the mechanics it uses, and checked against the rulesets that govern
            competition — IBJJF Gi and No-Gi, ADCC, and ACBJJ Battle.
          </p>
          <div class="mt-7 flex flex-wrap gap-2">
            <NuxtLink to="/explore" class="btn-primary">Explore the graph <ArrowRight :size="15" /></NuxtLink>
            <NuxtLink to="/techniques" class="btn-secondary">Browse techniques</NuxtLink>
          </div>
        </div>

        <dl class="mt-10 grid max-w-3xl grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          <div v-for="item in [
            { label: 'Techniques', value: stats?.techniques ?? '—' },
            { label: 'Positions', value: stats?.positions ?? '—' },
            { label: 'Typed edges', value: stats?.transitions ?? '—' },
            { label: 'Aliases', value: stats?.aliases ?? '—' },
            { label: 'Video refs', value: stats?.videos ?? '—' },
          ]" :key="item.label" class="rounded-2xl border border-ink-200 bg-white/80 px-4 py-3.5 shadow-card">
            <dt class="text-[11px] font-bold uppercase tracking-wider text-ink-400">{{ item.label }}</dt>
            <dd class="mt-1 font-display text-2xl font-extrabold text-ink-900">{{ item.value }}</dd>
          </div>
        </dl>
      </div>
    </section>

    <section class="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div class="max-w-2xl">
        <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Coverage</p>
        <h2 class="section-title mt-2">Four rulesets, one knowledge graph</h2>
        <p class="mt-3 text-sm leading-7 text-ink-500">
          A technique is not legal everywhere. Instead of one global flag, RollSense records each canonical
          technique against the rulesets that define modern grappling, together with its legality and minimum belt.
        </p>
      </div>

      <div class="mt-8 grid gap-4 sm:grid-cols-2">
        <article v-for="ruleSet in ruleSets" :key="ruleSet.code" class="card p-6">
          <div class="flex items-start justify-between gap-3">
            <span class="grid h-11 w-11 place-items-center rounded-xl bg-brand-50 text-brand-700">
              <component :is="ruleSet.icon" :size="20" />
            </span>
            <span class="badge border border-ink-200 bg-ink-50 text-ink-500">{{ ruleSet.tag }}</span>
          </div>
          <h3 class="mt-5 font-display text-lg font-bold text-ink-900">{{ ruleSet.name }}</h3>
          <p class="mt-2 text-sm leading-6 text-ink-600">{{ ruleSet.body }}</p>
        </article>
      </div>

      <div class="card mt-6 overflow-hidden">
        <div class="border-b border-ink-100 px-5 py-4">
          <h3 class="flex items-center gap-2 font-display text-base font-bold text-ink-900">
            <Scale :size="17" class="text-brand-600" /> How the rulesets differ
          </h3>
          <p class="mt-1 text-xs leading-5 text-ink-500">
            Orientation only — always check the current official rulebook for your division, belt and age group.
          </p>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full min-w-[720px] text-left text-sm">
            <thead class="border-b border-ink-200 bg-ink-50 text-[11px] font-bold uppercase tracking-wider text-ink-500">
              <tr>
                <th scope="col" class="px-5 py-3">Ruleset</th>
                <th scope="col" class="px-5 py-3">Format</th>
                <th scope="col" class="px-5 py-3">Strikes</th>
                <th scope="col" class="px-5 py-3">Leg locks and submissions</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-ink-100">
              <tr v-for="row in comparison" :key="row.name" class="align-top">
                <th scope="row" class="px-5 py-4 font-semibold text-ink-800">{{ row.name }}</th>
                <td class="px-5 py-4 text-ink-600">{{ row.format }}</td>
                <td class="px-5 py-4 text-ink-600">{{ row.strikes }}</td>
                <td class="px-5 py-4 text-ink-600">{{ row.legLocks }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="border-y border-ink-200 bg-white py-16">
      <div class="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div class="max-w-2xl">
          <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Inside the encyclopedia</p>
          <h2 class="section-title mt-2">Everything is connected</h2>
          <p class="mt-3 text-sm leading-7 text-ink-500">
            Techniques are not a flat list. Each record sits between the positions it starts and ends in, carries
            the mechanics it relies on, and keeps every name it is known by.
          </p>
        </div>

        <div class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div v-for="family in families" :key="family.title" class="card flex gap-4 p-5">
            <span class="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-brand-50 text-brand-700">
              <component :is="family.icon" :size="19" />
            </span>
            <div>
              <h3 class="font-display text-base font-bold text-ink-900">{{ family.title }}</h3>
              <p class="mt-1.5 text-sm leading-6 text-ink-600">{{ family.body }}</p>
            </div>
          </div>
        </div>

        <div class="mt-10 grid gap-6 lg:grid-cols-[1fr_1.1fr]">
          <div class="card p-6">
            <h3 class="flex items-center gap-2 font-display text-base font-bold text-ink-900">
              <ShieldCheck :size="17" class="text-brand-600" /> Legality is recorded, not assumed
            </h3>
            <p class="mt-2 text-sm leading-6 text-ink-600">
              Each ruleset entry stores a status and a minimum belt. A technique can be legal in one ruleset,
              restricted in another and illegal in a third.
            </p>
            <div class="mt-4 flex flex-wrap gap-2">
              <span class="badge border border-emerald-200 bg-emerald-50 text-emerald-700">Legal</span>
              <span class="badge border border-amber-200 bg-amber-50 text-amber-700">Restricted</span>
              <span class="badge border border-rose-200 bg-rose-50 text-rose-700">Illegal</span>
            </div>
            <ul class="mt-4 space-y-2 text-sm text-ink-600">
              <li class="flex gap-2"><Check :size="15" class="mt-0.5 shrink-0 text-emerald-600 dark:text-emerald-400" /> Legality is per ruleset and per minimum belt.</li>
              <li class="flex gap-2"><Check :size="15" class="mt-0.5 shrink-0 text-emerald-600 dark:text-emerald-400" /> Belt category uses the strictest IBJJF minimum.</li>
              <li class="flex gap-2"><Check :size="15" class="mt-0.5 shrink-0 text-emerald-600 dark:text-emerald-400" /> Restrictions and notes stay attached to the technique.</li>
            </ul>
          </div>

          <div class="card p-6">
            <div class="flex items-end justify-between gap-3">
              <h3 class="flex items-center gap-2 font-display text-base font-bold text-ink-900">
                <Award :size="17" class="text-brand-600" /> Techniques by belt category
              </h3>
              <span class="text-xs text-ink-400">{{ beltData?.total || 0 }} canonical</span>
            </div>
            <div class="mt-5 space-y-3">
              <div v-for="belt in belts" :key="belt.code" class="flex items-center gap-3">
                <span class="w-16 text-[11px] font-bold uppercase tracking-wider text-ink-500">{{ belt.code }}</span>
                <div class="h-2 flex-1 overflow-hidden rounded-full bg-ink-100">
                  <div class="h-full rounded-full bg-brand-500" :style="{ width: `${(belt.count / maxBelt) * 100}%` }" />
                </div>
                <span class="w-8 text-right text-xs font-bold text-ink-800">{{ belt.count }}</span>
              </div>
            </div>
            <p class="mt-4 text-[11px] leading-5 text-ink-400">
              {{ beltData?.method || 'Strictest minimum belt across the tracked rulesets.' }}
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div class="max-w-2xl">
        <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Provenance</p>
        <h2 class="section-title mt-2">From claim to canonical</h2>
        <p class="mt-3 text-sm leading-7 text-ink-500">
          Nothing writes directly into the encyclopedia. Contributions, scraped claims and corrections all pass
          through the same review gate, so every canonical record can be traced back to a decision.
        </p>
      </div>

      <ol class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <li v-for="(step, index) in pipeline" :key="step.title" class="card p-5">
          <span class="grid h-8 w-8 place-items-center rounded-full bg-brand-100 text-xs font-bold text-brand-700">{{ index + 1 }}</span>
          <h3 class="mt-4 font-display text-base font-bold text-ink-900">{{ step.title }}</h3>
          <p class="mt-1.5 text-sm leading-6 text-ink-600">{{ step.body }}</p>
        </li>
      </ol>

      <div class="mt-8 flex flex-wrap gap-2">
        <NuxtLink to="/contribute" class="btn-primary">Contribute a change <ArrowRight :size="15" /></NuxtLink>
        <NuxtLink to="/moderation" class="btn-secondary">Open the review queue</NuxtLink>
      </div>
    </section>

    <section class="mx-auto max-w-7xl px-4 pb-16 sm:px-6 lg:px-8">
      <div class="rounded-2xl border border-amber-200 bg-amber-50 p-6 sm:p-8">
        <div class="flex flex-col gap-4 sm:flex-row sm:items-start">
          <span class="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-amber-100 text-amber-700 dark:bg-amber-500/15 dark:text-amber-300">
            <Heart :size="20" />
          </span>
          <div>
            <h2 class="font-display text-lg font-bold text-amber-900 dark:text-amber-100">Reference, not instruction</h2>
            <p class="mt-2 max-w-3xl text-sm leading-7 text-amber-800 dark:text-amber-200">
              RollSense is built for exploration, not instruction. Techniques, legality notes and video references
              do not replace a qualified coach or your academy's guidance. Rulesets change and divisions differ —
              verify against the official rulebook. Train safely, tap early.
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="mx-auto max-w-7xl px-4 pb-20 sm:px-6 lg:px-8">
      <div class="relative overflow-hidden rounded-3xl border border-ink-200 bg-gradient-to-br from-brand-50 via-ink-50 to-emerald-50 px-6 py-10 sm:px-10">
        <div class="pointer-events-none absolute -right-24 -top-24 h-64 w-64 rounded-full bg-brand-100/60 blur-3xl" aria-hidden="true" />
        <div class="relative flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div class="max-w-xl">
            <h2 class="font-display text-2xl font-extrabold tracking-tight text-ink-900">Start where the map starts.</h2>
            <p class="mt-2 text-sm leading-6 text-ink-600">
              Pick a position, follow a transition, or search by any name you know.
            </p>
          </div>
          <div class="flex flex-wrap gap-2">
            <NuxtLink to="/explore" class="btn-primary"><GitBranch :size="15" /> Open the graph</NuxtLink>
            <NuxtLink to="/belts" class="btn-secondary">Belt progression</NuxtLink>
            <NuxtLink to="/search" class="btn-secondary"><Search :size="15" /> Search</NuxtLink>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>
