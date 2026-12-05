<script setup lang="ts">
import type { NavLink } from '~/composables/useNavLinks'

withDefaults(defineProps<{
  link: NavLink
  active: boolean
  /** Renders the link for the transparent hero chrome, where the background is a photograph. */
  transparent?: boolean
}>(), { transparent: false })
</script>

<template>
  <NuxtLink
    :to="link.to"
    class="group relative grid h-11 w-11 place-items-center rounded-xl transition"
    :class="active
      ? (transparent ? 'bg-white/15 text-white' : 'bg-brand-50 text-brand-700')
      : (transparent ? 'text-white/70 hover:bg-white/15 hover:text-white' : 'text-ink-500 hover:bg-ink-100 hover:text-brand-700')"
    :aria-label="link.label"
    :aria-current="active ? 'page' : undefined"
  >
    <component :is="link.icon" :size="20" :stroke-width="2" />

    <span
      v-if="active"
      class="absolute -left-[10px] top-1/2 h-6 w-1 -translate-y-1/2 rounded-r-full"
      :class="transparent ? 'bg-white' : 'bg-brand-600'"
      aria-hidden="true"
    />

    <span
      class="pointer-events-none absolute left-full top-1/2 z-50 ml-3 -translate-y-1/2 whitespace-nowrap rounded-lg border border-ink-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-ink-800 opacity-0 shadow-float transition group-hover:opacity-100 group-focus-visible:opacity-100 dark:bg-ink-100"
      aria-hidden="true"
    >
      {{ link.label }}
    </span>
  </NuxtLink>
</template>
