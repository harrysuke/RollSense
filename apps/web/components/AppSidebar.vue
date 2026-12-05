<script setup lang="ts">
import { isNavActive, navLinks, secondaryNavLinks } from '~/composables/useNavLinks'
import { useChromeMode } from '~/composables/useChromeMode'

const route = useRoute()
const { transparent } = useChromeMode()
</script>

<template>
  <aside
    class="fixed bottom-0 left-0 top-0 z-30 hidden w-16 flex-col items-center gap-1 border-r pt-20 pb-4 lg:flex"
    :class="transparent ? 'border-transparent bg-transparent' : 'border-ink-200 bg-white dark:bg-ink-100'"
    aria-label="Primary navigation"
  >
    <SidebarLink
      v-for="link in navLinks"
      :key="link.to"
      :link="link"
      :active="isNavActive(route.path, link.to)"
      :transparent="transparent"
    />

    <div
      class="mt-auto flex w-full flex-col items-center gap-1 border-t px-2 pt-3"
      :class="transparent ? 'border-white/20' : 'border-ink-200'"
    >
      <SidebarLink
        v-for="link in secondaryNavLinks"
        :key="link.to"
        :link="link"
        :active="isNavActive(route.path, link.to)"
        :transparent="transparent"
      />
    </div>
  </aside>
</template>
