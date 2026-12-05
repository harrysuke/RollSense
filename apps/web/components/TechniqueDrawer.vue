<script setup lang="ts">
import { X, ArrowUpRight, ShieldCheck, Link2, GitBranch, Clock3 } from 'lucide-vue-next'
import { beltColor, humanize, typeColor } from '~/composables/format'

const props = defineProps<{
  technique: any | null
  loading?: boolean
}>()
const emit = defineEmits<{ close: [] }>()

const activeTab = ref<'overview' | 'media' | 'chains'>('overview')
watch(() => props.technique?.id, () => { activeTab.value = 'overview' })
</script>

<template>
  <Teleport to="body">
    <div v-if="technique || loading" class="fixed inset-0 z-50">
      <div class="absolute inset-0 bg-ink-900/25 backdrop-blur-[2px] dark:bg-slate-950/60" @click="emit('close')" />
      <aside class="absolute right-0 top-0 flex h-full w-full max-w-xl flex-col border-l border-ink-200 bg-white shadow-float">
        <div class="flex items-center justify-between border-b border-ink-100 px-6 py-4">
          <div>
            <p class="text-[11px] font-bold uppercase tracking-widest text-brand-600">Technique detail</p>
            <h2 class="font-display text-xl font-bold text-ink-900">{{ technique?.name || 'Loading…' }}</h2>
          </div>
          <button class="grid h-9 w-9 place-items-center rounded-lg text-ink-400 hover:bg-ink-100" aria-label="Close drawer" @click="emit('close')">
            <X :size="19" />
          </button>
        </div>

        <div v-if="loading" class="grid flex-1 place-items-center text-sm text-ink-500">Loading reviewed record…</div>

        <template v-else-if="technique">
          <div class="flex gap-1 border-b border-ink-100 px-6 pt-3">
            <button v-for="tab in (['overview', 'media', 'chains'] as const)" :key="tab"
              class="border-b-2 px-3 py-2 text-sm font-semibold capitalize transition"
              :class="activeTab === tab ? 'border-brand-600 text-brand-700' : 'border-transparent text-ink-400 hover:text-ink-700'"
              @click="activeTab = tab">
              {{ tab }}
            </button>
          </div>

          <div class="thin-scroll flex-1 overflow-y-auto px-6 py-5">
            <template v-if="activeTab === 'overview'">
              <p class="text-sm leading-7 text-ink-600">{{ technique.summary }}</p>

              <div class="mt-5 flex flex-wrap gap-1.5">
                <span v-for="style in technique.styles" :key="style" class="badge border border-brand-200 bg-brand-50 text-brand-700">{{ style }}</span>
                <span v-for="mechanic in technique.mechanics" :key="mechanic" class="badge border border-ink-200 bg-ink-50 text-ink-600">{{ humanize(mechanic) }}</span>
                <span class="badge bg-ink-800 text-white dark:bg-zinc-100 dark:text-ink-900">{{ technique.difficulty }}</span>
                <span v-if="technique.belt_category" class="badge" :class="beltColor(technique.belt_category)">{{ technique.belt_category }} belt</span>
                <span class="badge bg-rose-50 text-rose-700">Risk {{ technique.risk_level }}</span>
              </div>

              <div class="mt-6">
                <h3 class="text-xs font-bold uppercase tracking-wider text-ink-400">Breakdown</h3>
                <ol class="mt-3 space-y-3">
                  <li v-for="step in technique.steps" :key="step.ordinal" class="flex gap-3 text-sm leading-6 text-ink-700">
                    <span class="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-brand-100 text-[11px] font-bold text-brand-700">{{ step.ordinal }}</span>
                    <span>{{ step.text_md }}</span>
                  </li>
                </ol>
              </div>

              <div class="mt-6">
                <h3 class="text-xs font-bold uppercase tracking-wider text-ink-400">Transitions</h3>
                <div class="mt-3 space-y-2">
                  <div v-for="tr in technique.transitions" :key="tr.id" class="flex items-center gap-2 rounded-xl border border-ink-200 bg-ink-50/60 px-3 py-2 text-xs">
                    <NuxtLink :to="`/positions/${tr.from}`" class="font-semibold text-ink-700 hover:text-brand-700">{{ tr.from_name }}</NuxtLink>
                    <span class="text-ink-300">→</span>
                    <NuxtLink :to="`/positions/${tr.to}`" class="font-semibold text-ink-700 hover:text-brand-700">{{ tr.to_name }}</NuxtLink>
                    <span class="badge ml-auto border" :class="typeColor(tr.type)">{{ humanize(tr.type) }}</span>
                  </div>
                </div>
              </div>

              <div class="mt-6">
                <h3 class="text-xs font-bold uppercase tracking-wider text-ink-400">Aliases & legality</h3>
                <div class="mt-3 flex flex-wrap gap-1.5">
                  <span v-for="alias in technique.aliases" :key="`${alias.text}-${alias.language}`" class="chip">
                    {{ alias.text }} <span class="text-ink-400">{{ alias.language }} · {{ alias.style }}</span>
                  </span>
                </div>
                <div class="mt-3 space-y-1.5">
                  <template v-for="rule in technique.rule_sets" :key="rule.code">
                    <div class="flex items-center gap-2 text-xs text-ink-600">
                      <ShieldCheck :size="14" class="text-emerald-600 dark:text-emerald-400" />
                      <span class="font-semibold">{{ humanize(rule.code) }}</span>
                      <span class="text-ink-400">{{ rule.legality }} · {{ humanize(rule.min_belt || 'WHITE') }} minimum</span>
                    </div>
                    <p v-if="rule.notes" class="text-[11px] leading-5 text-ink-400">{{ rule.notes }}</p>
                  </template>
                </div>
              </div>
            </template>

            <template v-else-if="activeTab === 'media'">
              <div v-if="technique.videos?.length" class="space-y-5">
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
              <div v-else class="rounded-xl border border-dashed border-ink-200 p-8 text-center text-sm text-ink-500">
                No reviewed video references yet. Suggest one from the contribute page.
              </div>
              <p class="mt-4 flex items-start gap-2 text-[11px] leading-5 text-ink-400">
                <Clock3 :size="13" class="mt-0.5 shrink-0" /> Embeds load only after you click, via youtube-nocookie.com. No video bytes are stored.
              </p>
            </template>

            <template v-else>
              <div v-if="technique.links?.length" class="space-y-2">
                <NuxtLink v-for="link in technique.links" :key="`${link.slug}-${link.relation}`"
                  :to="`/techniques/${link.slug}`"
                  class="flex items-center gap-3 rounded-xl border border-ink-200 px-3 py-2.5 hover:border-brand-200 hover:bg-brand-50">
                  <Link2 :size="15" class="text-brand-500" />
                  <span class="text-sm font-semibold text-ink-800">{{ link.name }}</span>
                  <span class="badge ml-auto bg-ink-100 text-ink-600">{{ humanize(link.relation) }}</span>
                </NuxtLink>
              </div>
              <div v-else class="rounded-xl border border-dashed border-ink-200 p-8 text-center text-sm text-ink-500">
                No curated chains recorded for this technique yet.
              </div>
              <NuxtLink :to="`/explore?from=${technique.transitions?.[0]?.from || 'open-guard'}`" class="btn-secondary mt-5 w-full">
                <GitBranch :size="15" /> Open in graph explorer
              </NuxtLink>
            </template>
          </div>

          <div class="border-t border-ink-100 px-6 py-4">
            <NuxtLink :to="`/techniques/${technique.slug}`" class="btn-primary w-full">
              Open full technique page <ArrowUpRight :size="15" />
            </NuxtLink>
          </div>
        </template>
      </aside>
    </div>
  </Teleport>
</template>
