<script setup lang="ts">
import {
  Check,
  ChevronDown,
  LogOut,
  Menu,
  Monitor,
  Moon,
  Search,
  Sun,
  UserRound,
  X,
} from 'lucide-vue-next'
import { DEMO_ACCOUNTS, useAuth } from '~/composables/useAuth'
import { isNavActive, navLinks, secondaryNavLinks } from '~/composables/useNavLinks'
import { useSearchModal } from '~/composables/useSearchModal'
import { useTheme, type ThemePreference } from '~/composables/useTheme'

const route = useRoute()
const { user, ready, login, logout, refresh } = useAuth()
const { preference, setTheme } = useTheme()
const { open: openSearch } = useSearchModal()
const mobileOpen = ref(false)
const roleOpen = ref(false)
const themeOpen = ref(false)
const mounted = ref(false)

const { transparent, syncScroll } = useChromeMode()

const themeOptions = [
  { value: 'light' as ThemePreference, label: 'Light', icon: Sun },
  { value: 'dark' as ThemePreference, label: 'Dark', icon: Moon },
  { value: 'system' as ThemePreference, label: 'System', icon: Monitor },
]
// Keep the first client render identical to SSR; the stored preference is applied after mount.
const shownPreference = computed(() => (mounted.value ? preference.value : 'system'))
const ThemeIcon = computed(() => themeOptions.find((option) => option.value === shownPreference.value)?.icon || Monitor)

/**
 * The header floats over the homepage hero until the page is scrolled (or the
 * mobile menu opens), so the carousel photograph reads straight through it.
 * Every other route keeps the solid, blurred bar.
 */
const onHero = computed(() => transparent.value && !mobileOpen.value)

async function signIn(email: string) {
  await login(email)
  roleOpen.value = false
  await refresh()
}

onMounted(() => {
  mounted.value = true
  if (!ready.value) refresh()
  syncScroll()
  window.addEventListener('scroll', syncScroll, { passive: true })
})

onBeforeUnmount(() => window.removeEventListener('scroll', syncScroll))
</script>

<template>
  <header
    class="sticky top-0 z-40 border-b transition-colors duration-300"
    :class="onHero ? 'border-transparent bg-transparent' : 'border-ink-200/80 bg-white/90 backdrop-blur'"
  >
    <div v-if="themeOpen || roleOpen" class="fixed inset-0 z-30" aria-hidden="true" @click="themeOpen = false; roleOpen = false" />
    <div class="mx-auto flex h-16 max-w-7xl items-center gap-3 px-4 sm:px-6 lg:px-8">
      <NuxtLink to="/" class="flex shrink-0 items-center gap-2.5" @click="mobileOpen = false">
        <span class="grid h-9 w-9 place-items-center overflow-hidden rounded-xl bg-brand-600 shadow-sm dark:bg-indigo-600">
          <img src="/favicon.svg" alt="" width="36" height="36" class="h-9 w-9" />
        </span>
        <span class="leading-none">
          <span class="block font-display text-lg font-extrabold tracking-tight" :class="onHero ? 'text-white' : 'text-ink-900'">RollSense</span>
          <span class="hidden text-[10px] font-semibold uppercase tracking-widest sm:block" :class="onHero ? 'text-white/60' : 'text-ink-400'">Grappling knowledge graph</span>
        </span>
      </NuxtLink>

      <div class="ml-auto hidden max-w-xs flex-1 md:block">
        <button
          class="flex h-10 w-full items-center gap-2 rounded-xl border px-3 text-sm transition"
          :class="onHero
            ? 'border-white/25 bg-white/10 text-white/70 hover:border-white/45 hover:bg-white/15 hover:text-white'
            : 'border-ink-200 bg-white text-ink-400 hover:border-brand-200 hover:text-brand-700'"
          aria-label="Open search"
          @click="openSearch()"
        >
          <Search :size="16" class="shrink-0" />
          <span class="truncate">Search techniques…</span>
          <kbd class="ml-auto shrink-0 rounded border px-1.5 py-0.5 text-[10px] font-semibold" :class="onHero ? 'border-white/25 bg-white/15 text-white/70' : 'border-ink-200 bg-ink-50 text-ink-400'">⌘K</kbd>
        </button>
      </div>

      <div class="relative ml-auto md:ml-0">
        <button
          class="grid h-10 w-10 place-items-center rounded-xl border transition"
          :class="onHero
            ? 'border-white/25 bg-white/10 text-white/85 hover:bg-white/20 hover:text-white'
            : 'border-ink-200 bg-white text-ink-600 hover:border-brand-200 hover:text-brand-700'"
          :aria-label="`Appearance: ${shownPreference}. Choose theme`"
          :title="`Appearance: ${shownPreference}`"
          @click="themeOpen = !themeOpen; roleOpen = false"
        >
          <component :is="ThemeIcon" :size="17" />
        </button>

        <div v-if="themeOpen" class="absolute right-0 top-12 z-50 w-44 rounded-2xl border border-ink-200 bg-white p-2 shadow-float">
          <p class="px-3 py-2 text-[11px] font-bold uppercase tracking-wider text-ink-400">Appearance</p>
          <button
            v-for="option in themeOptions"
            :key="option.value"
            class="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm transition"
            :class="preference === option.value ? 'bg-brand-50 text-brand-700' : 'text-ink-700 hover:bg-ink-100'"
            @click="setTheme(option.value); themeOpen = false"
          >
            <component :is="option.icon" :size="15" />
            <span class="font-medium">{{ option.label }}</span>
            <Check v-if="preference === option.value" :size="14" class="ml-auto" />
          </button>
        </div>
      </div>

      <div class="relative md:ml-0">
        <button
          v-if="!user"
          class="inline-flex h-10 items-center gap-2 rounded-xl border px-2.5 text-sm font-semibold transition sm:px-4"
          :class="onHero ? 'border-white/30 bg-white/10 text-white hover:bg-white/20' : 'btn-secondary'"
          @click="roleOpen = !roleOpen"
        >
          <UserRound :size="16" /> <span class="hidden sm:inline">Demo sign in</span> <ChevronDown :size="14" />
        </button>
        <button
          v-else
          class="flex h-10 items-center gap-2 rounded-xl border px-2.5 transition"
          :class="onHero ? 'border-white/25 bg-white/10 hover:bg-white/20' : 'border-ink-200 bg-white hover:border-brand-200'"
          @click="roleOpen = !roleOpen"
        >
          <span class="grid h-7 w-7 place-items-center rounded-lg bg-brand-100 text-xs font-bold text-brand-700">
            {{ user.display_name.charAt(0) }}
          </span>
          <span class="hidden text-left sm:block">
            <span class="block text-xs font-semibold" :class="onHero ? 'text-white' : 'text-ink-800'">{{ user.display_name }}</span>
            <span class="block text-[10px] font-bold uppercase tracking-wide" :class="onHero ? 'text-white/70' : 'text-brand-600'">{{ user.role }}</span>
          </span>
          <ChevronDown :size="14" :class="onHero ? 'text-white/70' : 'text-ink-400'" />
        </button>

        <div v-if="roleOpen" class="absolute right-0 top-12 z-50 w-64 rounded-2xl border border-ink-200 bg-white p-2 shadow-float">
          <template v-if="!user">
            <p class="px-3 py-2 text-[11px] font-bold uppercase tracking-wider text-ink-400">Switch demo role</p>
            <button
              v-for="account in DEMO_ACCOUNTS"
              :key="account.email"
              class="flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm text-ink-700 hover:bg-brand-50 hover:text-brand-700"
              @click="signIn(account.email)"
            >
              <span class="font-medium">{{ account.label }}</span>
              <span class="text-[10px] font-bold uppercase tracking-wide text-ink-400">{{ account.role }}</span>
            </button>
            <p class="mt-2 border-t border-ink-100 px-3 pt-2 text-[11px] leading-4 text-ink-400">
              Local demo identities only. Production uses magic links / OAuth.
            </p>
          </template>
          <template v-else>
            <div class="border-b border-ink-100 px-3 py-2">
              <p class="text-sm font-semibold text-ink-800">{{ user.display_name }}</p>
              <p class="truncate text-xs text-ink-400">{{ user.email }}</p>
            </div>
            <button class="mt-1 flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-ink-600 hover:bg-ink-100" @click="roleOpen = false">
              <UserRound :size="15" /> Switch role…
            </button>
            <button class="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-rose-600 hover:bg-rose-50" @click="logout(); roleOpen = false">
              <LogOut :size="15" /> Sign out
            </button>
          </template>
        </div>
      </div>

      <button
        class="grid h-10 w-10 place-items-center rounded-xl border lg:hidden"
        :class="onHero ? 'border-white/25 bg-white/10 text-white' : 'border-ink-200'"
        aria-label="Toggle menu"
        @click="mobileOpen = !mobileOpen"
      >
        <X v-if="mobileOpen" :size="18" />
        <Menu v-else :size="18" />
      </button>
    </div>

    <div v-if="mobileOpen" class="border-t border-ink-100 bg-white px-4 py-3 lg:hidden">
      <button
        class="mb-3 flex w-full items-center gap-2 rounded-xl border border-ink-200 bg-white px-3 py-2.5 text-sm text-ink-500"
        @click="mobileOpen = false; openSearch()"
      >
        <Search :size="16" class="text-ink-400" /> Search techniques, aliases, or jump to a page…
      </button>
      <NuxtLink
        v-for="link in navLinks"
        :key="link.to"
        :to="link.to"
        class="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium"
        :class="isNavActive(route.path, link.to) ? 'bg-brand-50 text-brand-700' : 'text-ink-600'"
        @click="mobileOpen = false"
      >
        <component :is="link.icon" :size="17" /> {{ link.label }}
      </NuxtLink>

      <div class="my-2 border-t border-ink-100" />

      <NuxtLink
        v-for="link in secondaryNavLinks"
        :key="link.to"
        :to="link.to"
        class="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium"
        :class="isNavActive(route.path, link.to) ? 'bg-brand-50 text-brand-700' : 'text-ink-600'"
        @click="mobileOpen = false"
      >
        <component :is="link.icon" :size="17" /> {{ link.label }}
      </NuxtLink>
    </div>
  </header>
</template>
