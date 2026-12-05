<script setup lang="ts">
import {
  ArrowLeft,
  ArrowRight,
  BookOpenText,
  CircleAlert,
  Clock3,
  GitBranch,
  Languages,
  Link2,
  ListOrdered,
  ShieldCheck,
  Sparkles,
} from 'lucide-vue-next'
import { beltColor, formatDuration, humanize, typeColor } from '~/composables/format'

const route = useRoute()
const slug = computed(() => String(route.params.slug || ''))

const { data: technique, error, pending } = await useApiFetch<any>(() => `/v1/techniques/${encodeURIComponent(slug.value)}`, {
  default: () => null,
})

const { data: chains } = await useApiFetch<{ chains: Array<{ depth: number; slug: string; name: string; relation: string; path: Array<{ name: string; relation: string }> }> }>(
  () => `/v1/techniques/${encodeURIComponent(slug.value)}/chains?depth=2&limit=8`,
  { default: () => ({ chains: [] }) },
)

useHead({
  title: () => technique.value?.name || 'Technique',
  meta: [{ name: 'description', content: () => technique.value?.summary || 'Reviewed submission grappling technique.' }],
})

const paragraphs = computed(() =>
  (technique.value?.description_md || '')
    .split(/\n\s*\n/)
    .map((part: string) => part.replace(/\*\*/g, '').replace(/\n/g, ' ').trim())
    .filter(Boolean),
)
const aliasesByLanguage = computed(() => {
  const grouped: Record<string, string[]> = {}
  for (const alias of technique.value?.aliases || []) {
    (grouped[alias.language] ||= []).push(alias.text)
  }
  return grouped
})
const outgoing = computed(() => (technique.value?.transitions || []).filter((t: any) => t.type !== 'ESCAPE'))
</script>

<template>
  <div class="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
    <NuxtLink to="/techniques" class="inline-flex items-center gap-1.5 text-sm font-semibold text-ink-500 hover:text-brand-700">
      <ArrowLeft :size="15" /> All techniques
    </NuxtLink>

    <div v-if="error || (!pending && !technique)" class="card mt-6 grid place-items-center px-6 py-16 text-center">
      <CircleAlert :size="30" class="text-amber-500" />
      <h1 class="mt-4 font-display text-xl font-bold text-ink-900">Technique not found</h1>
      <p class="mt-2 text-sm text-ink-500">This slug has no canonical reviewed record. Try the catalogue or search by alias.</p>
      <div class="mt-5 flex gap-2">
        <NuxtLink to="/techniques" class="btn-primary">Browse techniques</NuxtLink>
        <NuxtLink to="/search" class="btn-secondary">Search</NuxtLink>
      </div>
    </div>

    <div v-else-if="technique" class="mt-6">
      <div class="card overflow-hidden">
        <div class="relative border-b border-ink-100 bg-gradient-to-br from-brand-50 via-ink-50 to-emerald-50 px-6 py-8 sm:px-8">
          <div class="flex flex-wrap items-start justify-between gap-4">
            <div class="max-w-3xl">
              <div class="flex flex-wrap items-center gap-1.5">
                <span class="badge bg-brand-600 text-white dark:bg-indigo-600">Canonical</span>
                <span v-for="style in technique.styles" :key="style" class="badge border border-brand-200 bg-white text-brand-700">{{ style }}</span>
                <NuxtLink
                  v-if="technique.belt_category"
                  :to="{ path: '/belts', hash: `#${technique.belt_category.toLowerCase()}` }"
                  class="badge"
                  :class="beltColor(technique.belt_category)"
                >
                  {{ technique.belt_category }} belt
                </NuxtLink>
                <span class="badge bg-ink-800 text-white dark:bg-zinc-100 dark:text-ink-900">{{ technique.difficulty }}</span>
                <span class="badge bg-amber-50 text-amber-700">Risk {{ technique.risk_level }}</span>
              </div>
              <h1 class="mt-4 font-display text-3xl font-extrabold tracking-tight text-ink-900 sm:text-4xl">{{ technique.name }}</h1>
              <p class="mt-3 max-w-2xl text-base leading-7 text-ink-600">{{ technique.summary }}</p>
            </div>
            <NuxtLink :to="`/contribute?tech=${technique.slug}`" class="btn-secondary">
              Suggest an edit <ArrowRight :size="15" />
            </NuxtLink>
          </div>
        </div>

        <div class="grid gap-0 lg:grid-cols-[1fr_320px]">
          <div class="px-6 py-7 sm:px-8">
            <section>
              <h2 class="flex items-center gap-2 font-display text-lg font-bold text-ink-900"><Sparkles :size="18" class="text-brand-600" /> Reviewed video references</h2>
              <div v-if="technique.videos?.length" class="mt-4 grid gap-5 sm:grid-cols-2">
                <VideoFacade
                  v-for="video in technique.videos"
                  :key="video.external_id"
                  :external-id="video.external_id"
                  :title="video.title"
                  :channel-name="video.channel_name"
                  :start-seconds="video.start_seconds"
                  :duration-seconds="video.duration_seconds"
                  :thumbnail-url="video.thumbnail_url"
                />
              </div>
              <p v-else class="mt-3 text-sm text-ink-500">No reviewed video references yet. You can suggest one from the contribute page.</p>
            </section>

            <section class="mt-9">
              <h2 class="flex items-center gap-2 font-display text-lg font-bold text-ink-900"><BookOpenText :size="18" class="text-brand-600" /> Overview</h2>
              <p v-for="(paragraph, index) in paragraphs" :key="index" class="prose-rs mt-3">{{ paragraph }}</p>
            </section>

            <section class="mt-9">
              <h2 class="flex items-center gap-2 font-display text-lg font-bold text-ink-900"><ListOrdered :size="18" class="text-brand-600" /> Step-by-step</h2>
              <ol class="mt-4 space-y-3">
                <li v-for="step in technique.steps" :key="step.ordinal" class="flex gap-3 rounded-xl border border-ink-100 bg-ink-50/50 px-4 py-3">
                  <span class="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-brand-100 text-xs font-bold text-brand-700">{{ step.ordinal }}</span>
                  <span class="text-sm leading-6 text-ink-700">{{ step.text_md }}</span>
                </li>
              </ol>
              <p class="mt-3 flex items-center gap-1.5 text-xs text-ink-400"><Clock3 :size="13" /> Training practice only. Learn live under qualified supervision.</p>
            </section>

            <section class="mt-9">
              <h2 class="flex items-center gap-2 font-display text-lg font-bold text-ink-900"><GitBranch :size="18" class="text-brand-600" /> Transitions</h2>
              <div v-if="technique.transitions?.length" class="mt-4 overflow-hidden rounded-xl border border-ink-200">
                <div v-for="tr in technique.transitions" :key="tr.id" class="flex flex-wrap items-center gap-2 border-b border-ink-100 px-4 py-3 last:border-0">
                  <NuxtLink :to="`/positions/${tr.from}`" class="text-sm font-semibold text-ink-700 hover:text-brand-700">{{ tr.from_name }}</NuxtLink>
                  <ArrowRight :size="14" class="text-ink-300" />
                  <NuxtLink :to="`/positions/${tr.to}`" class="text-sm font-semibold text-ink-700 hover:text-brand-700">{{ tr.to_name }}</NuxtLink>
                  <span class="badge ml-auto border" :class="typeColor(tr.type)">{{ humanize(tr.type) }}</span>
                </div>
              </div>
              <p v-else class="mt-3 text-sm text-ink-500">No typed transitions recorded for this technique yet.</p>
              <NuxtLink
                :to="`/explore?from=${technique.transitions?.[0]?.from || 'open-guard'}`"
                class="btn-secondary mt-4"
              >
                <GitBranch :size="15" /> Open in graph explorer
              </NuxtLink>
            </section>

            <section class="mt-9">
              <h2 class="flex items-center gap-2 font-display text-lg font-bold text-ink-900"><Languages :size="18" class="text-brand-600" /> Names and aliases</h2>
              <div class="mt-4 grid gap-3 sm:grid-cols-2">
                <div v-for="(texts, language) in aliasesByLanguage" :key="language" class="rounded-xl border border-ink-200 bg-ink-50/50 p-3">
                  <p class="text-[11px] font-bold uppercase tracking-wider text-ink-400">{{ language }}</p>
                  <p class="mt-1.5 text-sm text-ink-700">{{ texts.join(' · ') }}</p>
                </div>
              </div>
            </section>

            <section class="mt-9">
              <h2 class="flex items-center gap-2 font-display text-lg font-bold text-ink-900"><Link2 :size="18" class="text-brand-600" /> Chains and follow-ups</h2>
              <div v-if="chains?.chains?.length" class="mt-4 grid gap-2 sm:grid-cols-2">
                <NuxtLink
                  v-for="chain in chains.chains"
                  :key="`${chain.slug}-${chain.depth}`"
                  :to="`/techniques/${chain.slug}`"
                  class="flex items-center gap-2 rounded-xl border border-ink-200 px-3 py-2.5 hover:border-brand-200 hover:bg-brand-50"
                >
                  <span class="badge bg-ink-100 text-ink-500">{{ chain.depth }} hop</span>
                  <span class="truncate text-sm font-semibold text-ink-800">{{ chain.name }}</span>
                  <span class="ml-auto shrink-0 text-[10px] font-bold uppercase text-brand-600">{{ chain.relation }}</span>
                </NuxtLink>
              </div>
              <p v-else class="mt-3 text-sm text-ink-500">No curated chains recorded yet.</p>
            </section>
          </div>

          <aside class="space-y-5 border-t border-ink-100 bg-ink-50/40 px-6 py-7 lg:border-l lg:border-t-0">
            <div class="card p-5">
              <h2 class="font-display text-base font-bold text-ink-900">At a glance</h2>
              <dl class="mt-4 space-y-3 text-sm">
                <div class="flex justify-between gap-3"><dt class="text-ink-500">Difficulty</dt><dd class="font-semibold text-ink-800">{{ technique.difficulty }}</dd></div>
                <div class="flex justify-between gap-3"><dt class="text-ink-500">Risk</dt><dd class="font-semibold text-ink-800">{{ technique.risk_level }}</dd></div>
                <div class="flex justify-between gap-3"><dt class="text-ink-500">Mechanics</dt><dd class="text-right font-semibold text-ink-800">{{ technique.mechanics.map(humanize).join(', ') || '—' }}</dd></div>
                <div class="flex justify-between gap-3"><dt class="text-ink-500">Transitions</dt><dd class="font-semibold text-ink-800">{{ technique.transitions?.length || 0 }}</dd></div>
              </dl>
            </div>

            <div class="card p-5">
              <h2 class="flex items-center gap-2 font-display text-base font-bold text-ink-900"><ShieldCheck :size="16" class="text-emerald-600 dark:text-emerald-400" /> Rules and legality</h2>
              <div class="mt-4 space-y-2.5">
                <div v-for="rule in technique.rule_sets" :key="rule.code" class="rounded-xl border border-ink-100 bg-white px-3 py-2.5">
                  <p class="text-xs font-bold text-ink-800">{{ humanize(rule.code) }}</p>
                  <p class="mt-0.5 flex items-center gap-1.5 text-[11px] text-ink-500">
                    <span :class="rule.legality === 'LEGAL' ? 'text-emerald-600 dark:text-emerald-400' : rule.legality === 'ILLEGAL' ? 'text-rose-600 dark:text-rose-400' : 'text-amber-600'">{{ rule.legality }}</span>
                    · <span class="badge" :class="beltColor(rule.min_belt)">{{ rule.min_belt || 'WHITE' }}</span> minimum
                  </p>
                  <p v-if="rule.notes" class="mt-1.5 text-[11px] leading-5 text-ink-500">{{ rule.notes }}</p>
                </div>
              </div>
            </div>

            <div class="card p-5">
              <h2 class="font-display text-base font-bold text-ink-900">Record provenance</h2>
              <p class="mt-2 text-xs leading-6 text-ink-500">
                Status <span class="font-semibold text-emerald-700">{{ technique.status }}</span>.
                Last reviewed {{ technique.updated_at }}. Claims and community submissions are held in a separate queue until approved.
              </p>
              <NuxtLink to="/moderation" class="btn-secondary mt-4 w-full">View review queue</NuxtLink>
            </div>
          </aside>
        </div>
      </div>
    </div>

    <div v-else class="card mt-6 grid h-64 place-items-center text-sm text-ink-400">Loading reviewed record…</div>
  </div>
</template>
