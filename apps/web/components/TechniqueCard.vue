<script setup lang="ts">
import { ArrowUpRight, CirclePlay, GitBranch } from 'lucide-vue-next'
import type { SearchHit } from '~/composables/useApi'
import { beltColor } from '~/composables/format'

const props = withDefaults(defineProps<{
  technique: SearchHit
  index?: number
}>(), { index: 0 })
</script>

<template>
  <NuxtLink
    :to="`/techniques/${props.technique.slug}`"
    class="card card-hover group flex h-full flex-col p-5"
  >
    <div class="flex items-start justify-between gap-3">
      <span class="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-brand-50 font-display text-base font-extrabold text-brand-700">
        {{ props.technique.name.charAt(0) }}
      </span>
      <span class="badge bg-ink-100 text-ink-500">{{ props.technique.difficulty || 'CORE' }}</span>
    </div>
    <h3 class="mt-4 font-display text-lg font-bold leading-snug text-ink-900 group-hover:text-brand-700">
      {{ props.technique.name }}
    </h3>
    <p class="mt-1.5 line-clamp-2 text-sm leading-6 text-ink-500">
      {{ props.technique.summary || 'A core technique in the reviewed submission-grappling syllabus.' }}
    </p>
    <p v-if="props.technique.matched_alias" class="mt-2 text-xs text-brand-600">
      matched alias: {{ props.technique.matched_alias }}
    </p>
    <div class="mt-auto flex flex-wrap items-center gap-1.5 pt-4">
      <span v-for="style in (props.technique.styles || []).slice(0, 2)" :key="style" class="badge border border-ink-200 bg-ink-50 text-ink-600">
        {{ style }}
      </span>
      <span v-if="props.technique.belt_category || props.technique.min_belt" class="badge" :class="beltColor(props.technique.belt_category || props.technique.min_belt)">
        {{ props.technique.belt_category || props.technique.min_belt }}
      </span>
      <span v-if="props.technique.video_count" class="inline-flex items-center gap-1 text-[11px] font-semibold text-ink-400">
        <CirclePlay :size="13" /> {{ props.technique.video_count }}
      </span>
      <ArrowUpRight :size="16" class="ml-auto text-ink-300 transition group-hover:text-brand-600" />
    </div>
  </NuxtLink>
</template>
