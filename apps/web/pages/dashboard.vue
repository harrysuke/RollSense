<script setup lang="ts">
import { Activity, AlertTriangle, ArrowRight, Gauge, Info, Layers3, Scale, ShieldCheck, Target, TrendingUp } from 'lucide-vue-next'

useHead({
  title: 'Competition KPI dashboard',
  meta: [
    {
      name: 'description',
      content:
        'Efficiency of the RollSense technique library across Olympic Judo, Freestyle and Greco-Roman wrestling, UFC, UFC BJJ, IBJJF, ADCC and ACBJJ.',
    },
  ],
})

interface CompetitionKpi {
  code: string
  label: string
  short: string
  family: string
  org: string
  coverage: 'EXACT' | 'PROXY' | 'STYLE'
  note: string
  pool: number
  pool_share_of_db: number
  adjudicated: number
  adjudicated_share: number
  unadjudicated: number
  legal: number
  restricted: number
  illegal: number
  legal_share_of_adjudicated: number
  actionable: number
  actionable_rate: number
  chainable: number
  chainable_rate: number
  documented: number
  documented_rate: number
  mean_depth: number
  with_video: number
  video_rate: number
  with_primary_video: number
  primary_video_rate: number
  with_verified_video: number
  verified_video_rate: number
  scoring_techniques: number
  scoring_rate: number
  transitions: number
  scoring_transitions: number
  scoring_transition_rate: number
  efficiency_index: number
  confidence: 'HIGH' | 'MEDIUM' | 'LOW'
  efficiency_components: Record<string, number>
}

interface LibraryHealth {
  techniques: number
  positions: number
  with_transitions: number
  with_links: number
  with_steps: number
  with_video: number
  with_primary_video: number
  with_verified_video: number
  median_transitions: number
  mean_depth: number
  by_difficulty: Record<string, number>
  by_risk: Record<string, number>
  by_style: Record<string, number>
}

interface CrossContext {
  techniques: number
  reachable_histogram: Record<string, number>
  usable_histogram: Record<string, number>
  single_context: number
  multi_context: number
  multi_context_share: number
}

interface TechniqueFit {
  slug: string
  name: string
  difficulty: string
  risk: string
  styles: string[]
  mechanics: string[]
  reachable: string[]
  usable: string[]
  scoreable: string[]
  reach_count: number
  usable_count: number
  depth: number
  transitions: number
  links: number
}

interface QueueItem {
  technique: string
  slug: string
  competition: string
  competition_code: string
  family: string
  coverage: string
  mechanics: string[]
  stakes: 'scoring' | 'positional'
  depth: number
}

interface DashboardPayload {
  generated_at: string
  data_as_of: string | null
  library: LibraryHealth
  competitions: CompetitionKpi[]
  cross_context: CrossContext
  technique_fit: TechniqueFit[]
  adjudication_queue: QueueItem[]
  methodology: {
    weights: Record<string, number>
    components: string[]
    documentation_targets: { description_chars: number; steps: number }
    note: string
  }
}

const { data, pending, error } = await useApiFetch<DashboardPayload>('/v1/dashboard', {
  default: () => null as unknown as DashboardPayload,
})

const COMPONENT_LABELS: Record<string, { label: string; hint: string }> = {
  legality: { label: 'Legality', hint: 'Share of adjudicated entries that are legal' },
  actionable: { label: 'Actionable', hint: 'Share with at least one transition' },
  chainable: { label: 'Chainable', hint: 'Share linked into a technique chain' },
  documentation: { label: 'Documentation', hint: 'Mean description + step depth' },
  scoring: { label: 'Scoring', hint: 'Share that converts into points or a finish' },
}

const familyFilters = [
  { code: 'ALL', label: 'All' },
  { code: 'OLYMPIC', label: 'Olympic' },
  { code: 'BJJ', label: 'BJJ' },
  { code: 'MMA', label: 'MMA' },
  { code: 'WRESTLING', label: 'Wrestling' },
]

const activeFamily = ref('ALL')
const sortMode = ref<'index' | 'pool'>('index')
const queueFilter = ref<'all' | 'scoring'>('all')

const competitions = computed(() => data.value?.competitions || [])
const filteredCompetitions = computed(() => {
  const list = competitions.value.filter(
    (c) => activeFamily.value === 'ALL' || c.family === activeFamily.value,
  )
  return [...list].sort((a, b) =>
    sortMode.value === 'index'
      ? b.efficiency_index - a.efficiency_index
      : b.pool - a.pool,
  )
})

const library = computed(() => data.value?.library)
const cross = computed(() => data.value?.cross_context)

const libraryCards = computed(() => {
  const lib = library.value
  if (!lib) return []
  return [
    {
      label: 'Techniques',
      value: lib.techniques,
      sub: `${lib.positions} positions in the graph`,
      icon: Layers3,
      tone: 'brand' as const,
    },
    {
      label: 'Executable',
      value: lib.with_transitions,
      sub: `${Math.round((lib.with_transitions / lib.techniques) * 100)}% carry a transition`,
      icon: Activity,
      tone: 'emerald' as const,
    },
    {
      label: 'Chainable',
      value: lib.with_links,
      sub: `${Math.round((lib.with_links / lib.techniques) * 100)}% linked into a chain`,
      icon: Target,
      tone: 'sky' as const,
    },
    {
      label: 'Documented',
      value: `${Math.round(lib.mean_depth * 100)}%`,
      sub: 'mean description + step depth',
      icon: ShieldCheck,
      tone: 'amber' as const,
    },
  ]
})

const topMovers = computed(() =>
  (data.value?.technique_fit || [])
    .filter((t) => t.usable_count > 0)
    .slice(0, 10),
)

const queue = computed(() => {
  const items = data.value?.adjudication_queue || []
  const filtered = queueFilter.value === 'all' ? items : items.filter((i) => i.stakes === 'scoring')
  const seen = new Set<string>()
  return filtered.filter((item) => {
    const key = `${item.technique}|${item.competition_code}`
    if (seen.has(key)) return false
    seen.add(key)
    return true
  })
})

const coverageMix = computed(() =>
  competitions.value.map((c) => {
    const legal = c.legal
    const restricted = c.restricted
    const illegal = c.illegal
    const gap = c.unadjudicated
    const total = Math.max(c.pool, 1)
    return {
      code: c.code,
      short: c.short,
      total: c.pool,
      legal: (legal / total) * 100,
      restricted: (restricted / total) * 100,
      illegal: (illegal / total) * 100,
      gap: (gap / total) * 100,
    }
  }),
)

const reachableBars = computed(() => {
  const hist = cross.value?.reachable_histogram || {}
  const max = Math.max(...Object.values(hist).map(Number), 1)
  return Object.entries(hist)
    .sort((a, b) => Number(a[0]) - Number(b[0]))
    .map(([k, v]) => ({ label: k, value: Number(v), pct: (Number(v) / max) * 100 }))
})

const usableBars = computed(() => {
  const hist = cross.value?.usable_histogram || {}
  const max = Math.max(...Object.values(hist).map(Number), 1)
  return Object.entries(hist)
    .sort((a, b) => Number(a[0]) - Number(b[0]))
    .map(([k, v]) => ({ label: k, value: Number(v), pct: (Number(v) / max) * 100 }))
})

const coverageTone = (c: CompetitionKpi) => {
  if (c.coverage === 'EXACT') return 'bg-emerald-50 text-emerald-700 border-emerald-200'
  if (c.coverage === 'PROXY') return 'bg-amber-50 text-amber-700 border-amber-200'
  return 'bg-ink-100 text-ink-600 border-ink-200'
}

const confidenceTone = (c: CompetitionKpi) => {
  if (c.confidence === 'HIGH') return 'bg-emerald-500'
  if (c.confidence === 'MEDIUM') return 'bg-amber-500'
  return 'bg-rose-500'
}

const indexTone = (value: number) => {
  if (value >= 80) return 'text-emerald-600 dark:text-emerald-500'
  if (value >= 65) return 'text-brand-600 dark:text-brand-400'
  if (value >= 50) return 'text-amber-600 dark:text-amber-500'
  return 'text-rose-600 dark:text-rose-500'
}

const componentColor = (key: string) => {
  const map: Record<string, string> = {
    legality: 'bg-emerald-500',
    actionable: 'bg-brand-500',
    chainable: 'bg-sky-500',
    documentation: 'bg-amber-500',
    scoring: 'bg-violet-500',
  }
  return map[key] || 'bg-ink-400'
}

const familyTone = (family: string) => {
  const map: Record<string, string> = {
    OLYMPIC: 'bg-amber-50 text-amber-700 border-amber-200',
    BJJ: 'bg-brand-50 text-brand-700 border-brand-200',
    MMA: 'bg-rose-50 text-rose-700 border-rose-200',
    WRESTLING: 'bg-slate-100 text-slate-700 border-slate-200',
  }
  return map[family] || 'bg-ink-100 text-ink-700 border-ink-200'
}

const shortCode = (code: string) => {
  const found = competitions.value.find((c) => c.code === code)
  return found ? found.short : code
}
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div class="max-w-3xl">
        <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Library intelligence</p>
        <h1 class="section-title mt-2">Competition KPI dashboard</h1>
        <p class="mt-3 text-sm leading-7 text-ink-600">
          How efficiently the {{ library?.techniques || 0 }}-technique RollSense library can actually be used under
          competition rules — Olympic Judo, Freestyle and Greco-Roman wrestling, UFC, UFC BJJ, IBJJF, ADCC, ACBJJ,
          Sambo and Catch Wrestling. Every figure is computed from the canonical SQLite tables at read time.
        </p>
      </div>
      <div class="text-right">
        <p class="text-xs uppercase tracking-wider text-ink-400">Data as of</p>
        <p class="mt-1 font-mono text-sm text-ink-700">{{ data?.data_as_of || '—' }}</p>
      </div>
    </div>

    <div v-if="error" class="card mt-6 border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">
      Could not load the dashboard payload. Please retry.
    </div>

    <template v-else>
      <!-- Library level KPIs -->
      <div class="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div v-for="card in libraryCards" :key="card.label" class="card p-5">
          <div class="flex items-center justify-between">
            <p class="text-[11px] font-bold uppercase tracking-widest text-ink-400">{{ card.label }}</p>
            <component :is="card.icon" :size="16" class="text-ink-300" />
          </div>
          <p class="mt-3 font-display text-3xl font-extrabold text-ink-900">{{ card.value }}</p>
          <p class="mt-1 text-xs text-ink-500">{{ card.sub }}</p>
        </div>
      </div>

      <p v-if="pending" class="mt-10 text-sm text-ink-500">Computing competition KPIs…</p>

      <!-- Competition scorecard -->
      <section class="mt-12">
        <div class="flex flex-wrap items-end justify-between gap-4 border-b border-ink-200 pb-4">
          <div class="max-w-2xl">
            <h2 class="font-display text-xl font-bold text-ink-900">Competition scorecard</h2>
            <p class="mt-1 text-sm text-ink-500">
              Each card is one competition: its technical pool, how much of that pool has been adjudicated under its
              rules, and the composite efficiency index built from the five published components.
            </p>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <button
              v-for="f in familyFilters"
              :key="f.code"
              type="button"
              class="chip"
              :class="activeFamily === f.code ? 'chip-active' : ''"
              @click="activeFamily = f.code"
            >
              {{ f.label }}
            </button>
            <div class="ml-1 flex items-center gap-1 rounded-xl border border-ink-200 bg-white p-1">
              <button
                type="button"
                class="rounded-lg px-2.5 py-1 text-xs font-semibold"
                :class="sortMode === 'index' ? 'bg-brand-600 text-white' : 'text-ink-500'"
                @click="sortMode = 'index'"
              >
                Index
              </button>
              <button
                type="button"
                class="rounded-lg px-2.5 py-1 text-xs font-semibold"
                :class="sortMode === 'pool' ? 'bg-brand-600 text-white' : 'text-ink-500'"
                @click="sortMode = 'pool'"
              >
                Pool
              </button>
            </div>
          </div>
        </div>

        <div class="mt-5 grid gap-4 lg:grid-cols-2">
          <article v-for="c in filteredCompetitions" :key="c.code" class="card p-5">
            <div class="flex flex-wrap items-start justify-between gap-3">
              <div>
                <div class="flex flex-wrap items-center gap-2">
                  <h3 class="font-display text-lg font-bold text-ink-900">{{ c.label }}</h3>
                  <span class="badge border" :class="familyTone(c.family)">{{ c.family }}</span>
                </div>
                <p class="mt-1 text-xs text-ink-500">{{ c.org }}</p>
              </div>
              <div class="text-right">
                <p class="font-display text-3xl font-extrabold" :class="indexTone(c.efficiency_index)">
                  {{ c.efficiency_index }}
                </p>
                <p class="text-[10px] font-bold uppercase tracking-widest text-ink-400">index</p>
              </div>
            </div>

            <div class="mt-4 space-y-2">
              <div v-for="(value, key) in c.efficiency_components" :key="key" class="flex items-center gap-3">
                <span class="w-24 shrink-0 text-[11px] font-semibold text-ink-500">
                  {{ COMPONENT_LABELS[key]?.label || key }}
                </span>
                <div class="h-2 flex-1 overflow-hidden rounded-full bg-ink-100">
                  <div
                    class="h-full rounded-full"
                    :class="componentColor(key)"
                    :style="{ width: `${Math.round(value * 100)}%` }"
                  />
                </div>
                <span class="w-12 shrink-0 text-right font-mono text-[11px] text-ink-600">
                  {{ Math.round(value * 100) }}%
                </span>
              </div>
            </div>

            <dl class="mt-4 grid grid-cols-3 gap-3 border-t border-ink-100 pt-4 text-center">
              <div>
                <dt class="text-[10px] font-bold uppercase tracking-wider text-ink-400">Pool</dt>
                <dd class="mt-1 font-display text-lg font-bold text-ink-900">{{ c.pool }}</dd>
              </div>
              <div>
                <dt class="text-[10px] font-bold uppercase tracking-wider text-ink-400">Legal</dt>
                <dd class="mt-1 font-display text-lg font-bold text-emerald-600 dark:text-emerald-500">{{ c.legal }}</dd>
              </div>
              <div>
                <dt class="text-[10px] font-bold uppercase tracking-wider text-ink-400">Unruled</dt>
                <dd class="mt-1 font-display text-lg font-bold" :class="c.unadjudicated ? 'text-amber-600 dark:text-amber-500' : 'text-ink-400'">
                  {{ c.unadjudicated }}
                </dd>
              </div>
            </dl>

            <div class="mt-4 flex items-start gap-2 rounded-xl bg-ink-50 px-3 py-2.5 text-[11px] leading-5 text-ink-500">
              <Info :size="13" class="mt-0.5 shrink-0" />
              <p>{{ c.note }}</p>
            </div>

            <div class="mt-3 flex flex-wrap items-center gap-2 text-[10px] font-bold uppercase tracking-wider">
              <span class="badge border" :class="coverageTone(c)">{{ c.coverage }} coverage</span>
              <span class="inline-flex items-center gap-1.5 text-ink-500">
                <span class="h-1.5 w-1.5 rounded-full" :class="confidenceTone(c)" />
                {{ c.confidence }} confidence
              </span>
            </div>
          </article>
        </div>
      </section>

      <!-- Legality & coverage gap -->
      <section class="mt-12">
        <div class="border-b border-ink-200 pb-4">
          <h2 class="font-display text-xl font-bold text-ink-900">Legality and coverage gap</h2>
          <p class="mt-1 max-w-3xl text-sm text-ink-500">
            How each competition's technical pool breaks down. Amber is the rule-set drag — restricted entries that
            still work under conditions. Rose is a prohibition. Grey is the pool that has never been ruled on.
          </p>
        </div>

        <div class="card mt-5 p-5">
          <div class="space-y-4">
            <div v-for="row in coverageMix" :key="row.code" class="flex items-center gap-4">
              <span class="w-32 shrink-0 truncate text-xs font-semibold text-ink-600">{{ row.short }}</span>
              <div class="flex h-6 flex-1 overflow-hidden rounded-lg bg-ink-100">
                <div class="bg-emerald-500" :style="{ width: `${row.legal}%` }" :title="`${row.legal.toFixed(1)}% legal`" />
                <div class="bg-amber-500" :style="{ width: `${row.restricted}%` }" :title="`${row.restricted.toFixed(1)}% restricted`" />
                <div class="bg-rose-500" :style="{ width: `${row.illegal}%` }" :title="`${row.illegal.toFixed(1)}% illegal`" />
                <div class="bg-ink-300" :style="{ width: `${row.gap}%` }" :title="`${row.gap.toFixed(1)}% unadjudicated`" />
              </div>
              <span class="w-14 shrink-0 text-right font-mono text-xs text-ink-600">{{ row.total }}</span>
            </div>
          </div>

          <div class="mt-5 flex flex-wrap gap-4 border-t border-ink-100 pt-4 text-[11px] font-semibold text-ink-500">
            <span class="inline-flex items-center gap-1.5"><span class="h-2.5 w-2.5 rounded-sm bg-emerald-500" /> Legal</span>
            <span class="inline-flex items-center gap-1.5"><span class="h-2.5 w-2.5 rounded-sm bg-amber-500" /> Restricted</span>
            <span class="inline-flex items-center gap-1.5"><span class="h-2.5 w-2.5 rounded-sm bg-rose-500" /> Illegal</span>
            <span class="inline-flex items-center gap-1.5"><span class="h-2.5 w-2.5 rounded-sm bg-ink-300" /> Not yet adjudicated</span>
          </div>
        </div>
      </section>

      <!-- Cross-context leverage -->
      <section class="mt-12">
        <div class="border-b border-ink-200 pb-4">
          <h2 class="font-display text-xl font-bold text-ink-900">Cross-context leverage</h2>
          <p class="mt-1 max-w-3xl text-sm text-ink-500">
            A technique that is legal under more than one rule set is worth more than two techniques that each work in
            one place. {{ cross?.multi_context }} of {{ cross?.techniques }} techniques
            ({{ cross?.multi_context_share }}%) are usable in more than one competition.
          </p>
        </div>

        <div class="mt-5 grid gap-4 lg:grid-cols-2">
          <div class="card p-5">
            <p class="text-[11px] font-bold uppercase tracking-widest text-ink-400">Reachable in N competitions</p>
            <div class="mt-4 space-y-2">
              <div v-for="bar in reachableBars" :key="`r-${bar.label}`" class="flex items-center gap-3">
                <span class="w-7 shrink-0 text-right font-mono text-xs text-ink-500">{{ bar.label }}</span>
                <div class="h-5 flex-1 overflow-hidden rounded-md bg-ink-100">
                  <div class="h-full rounded-md bg-brand-500" :style="{ width: `${bar.pct}%` }" />
                </div>
                <span class="w-10 shrink-0 text-right font-mono text-xs text-ink-600">{{ bar.value }}</span>
              </div>
            </div>
          </div>

          <div class="card p-5">
            <p class="text-[11px] font-bold uppercase tracking-widest text-ink-400">Legally usable in N competitions</p>
            <div class="mt-4 space-y-2">
              <div v-for="bar in usableBars" :key="`u-${bar.label}`" class="flex items-center gap-3">
                <span class="w-7 shrink-0 text-right font-mono text-xs text-ink-500">{{ bar.label }}</span>
                <div class="h-5 flex-1 overflow-hidden rounded-md bg-ink-100">
                  <div class="h-full rounded-md bg-emerald-500" :style="{ width: `${bar.pct}%` }" />
                </div>
                <span class="w-10 shrink-0 text-right font-mono text-xs text-ink-600">{{ bar.value }}</span>
              </div>
            </div>
            <p class="mt-4 border-t border-ink-100 pt-3 text-[11px] leading-5 text-ink-500">
              {{ cross?.single_context }} techniques are usable in at most one competition — the long tail where the
              library is thin.
            </p>
          </div>
        </div>
      </section>

      <!-- Top movers -->
      <section class="mt-12">
        <div class="border-b border-ink-200 pb-4">
          <h2 class="font-display text-xl font-bold text-ink-900">Highest-leverage techniques</h2>
          <p class="mt-1 max-w-3xl text-sm text-ink-500">
            The techniques that carry the most competition weight — each one is adjudicated legal under the most
            rule sets in the library.
          </p>
        </div>

        <div class="card mt-5 overflow-hidden">
          <table class="w-full text-left text-sm">
            <thead class="border-b border-ink-200 bg-ink-50 text-[10px] uppercase tracking-widest text-ink-400">
              <tr>
                <th class="px-4 py-3 font-bold">Technique</th>
                <th class="hidden px-4 py-3 font-bold sm:table-cell">Styles</th>
                <th class="px-4 py-3 text-right font-bold">Reachable</th>
                <th class="px-4 py-3 text-right font-bold">Usable</th>
                <th class="hidden px-4 py-3 font-bold md:table-cell">Competitions</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="t in topMovers"
                :key="t.slug"
                class="border-b border-ink-100 last:border-0 hover:bg-ink-50"
              >
                <td class="px-4 py-3">
                  <NuxtLink :to="`/techniques/${t.slug}`" class="font-semibold text-ink-900 hover:text-brand-700">
                    {{ t.name }}
                  </NuxtLink>
                  <span class="ml-2 text-[10px] font-bold uppercase tracking-wider text-ink-400">{{ t.difficulty }}</span>
                </td>
                <td class="hidden px-4 py-3 sm:table-cell">
                  <span class="text-xs text-ink-500">{{ t.styles.filter((s) => s !== 'ANY').join(', ') || '—' }}</span>
                </td>
                <td class="px-4 py-3 text-right font-mono text-xs text-ink-600">{{ t.reach_count }}</td>
                <td class="px-4 py-3 text-right">
                  <span class="font-mono text-xs font-bold text-emerald-600 dark:text-emerald-500">{{ t.usable_count }}</span>
                </td>
                <td class="hidden px-4 py-3 md:table-cell">
                  <div class="flex flex-wrap gap-1">
                    <span
                      v-for="code in t.usable"
                      :key="code"
                      class="badge bg-ink-100 text-ink-600"
                    >
                      {{ shortCode(code) }}
                    </span>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- Adjudication queue -->
      <section class="mt-12">
        <div class="flex flex-wrap items-end justify-between gap-4 border-b border-ink-200 pb-4">
          <div class="max-w-3xl">
            <h2 class="font-display text-xl font-bold text-ink-900">Adjudication queue</h2>
            <p class="mt-1 text-sm text-ink-500">
              Techniques that sit inside a competition's pool but have never been ruled on by that rule set. This is
              the highest-value editorial work available — it converts pool size into usable pool.
            </p>
          </div>
          <div class="flex items-center gap-1 rounded-xl border border-ink-200 bg-white p-1">
            <button
              type="button"
              class="rounded-lg px-2.5 py-1 text-xs font-semibold"
              :class="queueFilter === 'all' ? 'bg-brand-600 text-white' : 'text-ink-500'"
              @click="queueFilter = 'all'"
            >
              All
            </button>
            <button
              type="button"
              class="rounded-lg px-2.5 py-1 text-xs font-semibold"
              :class="queueFilter === 'scoring' ? 'bg-brand-600 text-white' : 'text-ink-500'"
              @click="queueFilter = 'scoring'"
            >
              Scoring only
            </button>
          </div>
        </div>

        <div class="card mt-5 overflow-hidden">
          <table class="w-full text-left text-sm">
            <thead class="border-b border-ink-200 bg-ink-50 text-[10px] uppercase tracking-widest text-ink-400">
              <tr>
                <th class="px-4 py-3 font-bold">Technique</th>
                <th class="px-4 py-3 font-bold">Missing ruling for</th>
                <th class="hidden px-4 py-3 font-bold md:table-cell">Mechanics</th>
                <th class="px-4 py-3 text-right font-bold">Stakes</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in queue.slice(0, 25)" :key="`${item.slug}-${item.competition_code}`" class="border-b border-ink-100 last:border-0 hover:bg-ink-50">
                <td class="px-4 py-3">
                  <NuxtLink :to="`/techniques/${item.slug}`" class="font-semibold text-ink-900 hover:text-brand-700">
                    {{ item.technique }}
                  </NuxtLink>
                </td>
                <td class="px-4 py-3">
                  <span class="badge border" :class="familyTone(item.family)">{{ item.competition }}</span>
                </td>
                <td class="hidden px-4 py-3 md:table-cell">
                  <span class="text-xs text-ink-500">{{ item.mechanics.join(', ') || '—' }}</span>
                </td>
                <td class="px-4 py-3 text-right">
                  <span
                    class="badge"
                    :class="item.stakes === 'scoring' ? 'bg-rose-50 text-rose-700' : 'bg-ink-100 text-ink-600'"
                  >
                    {{ item.stakes }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
          <p class="border-t border-ink-100 px-4 py-3 text-xs text-ink-500">
            Showing {{ Math.min(queue.length, 25) }} of {{ queue.length }} open rulings.
          </p>
        </div>
      </section>

      <!-- Methodology -->
      <section class="mt-12">
        <div class="border-b border-ink-200 pb-4">
          <h2 class="font-display text-xl font-bold text-ink-900">Methodology</h2>
        </div>

        <div class="mt-5 grid gap-4 lg:grid-cols-2">
          <div class="card p-5">
            <div class="flex items-center gap-2">
              <Scale :size="16" class="text-ink-400" />
              <h3 class="font-display text-sm font-bold text-ink-900">Composite index</h3>
            </div>
            <p class="mt-3 text-xs leading-6 text-ink-600">{{ data?.methodology.note }}</p>
            <div class="mt-4 space-y-2">
              <div v-for="(weight, key) in data?.methodology.weights || {}" :key="key" class="flex items-center gap-3">
                <span class="w-28 shrink-0 text-[11px] font-semibold text-ink-500">
                  {{ COMPONENT_LABELS[key]?.label || key }}
                </span>
                <div class="h-1.5 flex-1 overflow-hidden rounded-full bg-ink-100">
                  <div class="h-full rounded-full bg-ink-700" :style="{ width: `${weight * 100 / 0.35}%` }" />
                </div>
                <span class="w-10 shrink-0 text-right font-mono text-[11px] text-ink-600">{{ weight }}</span>
              </div>
            </div>
          </div>

          <div class="card p-5">
            <div class="flex items-center gap-2">
              <AlertTriangle :size="16" class="text-amber-500" />
              <h3 class="font-display text-sm font-bold text-ink-900">What this dashboard cannot tell you</h3>
            </div>
            <ul class="mt-3 space-y-2.5 text-xs leading-6 text-ink-600">
              <li>
                <span class="font-semibold text-ink-900">No win-rate data.</span>
                The database records what is legal and how a technique is structured — never whether it wins a match.
                The index measures usability, not results.
              </li>
              <li>
                <span class="font-semibold text-ink-900">Freestyle and Greco-Roman share a pool.</span>
                No column separates the two Olympic wrestling disciplines, and Greco-Roman's upper-body bias is not
                represented.
              </li>
              <li>
                <span class="font-semibold text-ink-900">There is no MMA rule set.</span>
                UFC figures are proxied through ACBJJ, IBJJF No-Gi and ADCC, which flatters the grappling side of the
                pool.
              </li>
              <li>
                <span class="font-semibold text-ink-900">Unadjudicated is not legal.</span>
                A technique with no ruling is reported in the grey band, never counted as legal.
              </li>
            </ul>
          </div>
        </div>

        <div class="mt-4 flex flex-wrap items-center gap-3 rounded-2xl border border-brand-200 bg-brand-50 px-4 py-3 text-xs text-brand-800 dark:border-indigo-200/30 dark:bg-indigo-950/40 dark:text-indigo-100">
          <Gauge :size="16" class="shrink-0" />
          <p>
            <span class="font-semibold">Confidence tier:</span>
            <span class="font-medium">HIGH</span> means the competition has a dedicated rule set and at least 80% of
            its pool is adjudicated. <span class="font-medium">MEDIUM</span> means the ruleset is a proxy or the pool
            is only partly ruled on. <span class="font-medium">LOW</span> means the competition is modelled by style
            taxonomy alone and legality cannot be scored at all.
          </p>
        </div>
      </section>
    </template>
  </div>
</template>
