<script setup lang="ts">
import { useSearchModal } from '~/composables/useSearchModal'

const { open: openSearch, close: closeSearch, isOpen: searchIsOpen } = useSearchModal()

function isTyping(target: EventTarget | null) {
  const element = target as HTMLElement | null
  return !!element && (
    element.tagName === 'INPUT'
    || element.tagName === 'TEXTAREA'
    || element.tagName === 'SELECT'
    || element.isContentEditable
  )
}

function onGlobalKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape' && searchIsOpen.value) {
    closeSearch()
    return
  }
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault()
    openSearch()
    return
  }
  if (event.key === '/' && !searchIsOpen.value && !event.metaKey && !event.ctrlKey && !isTyping(event.target)) {
    event.preventDefault()
    openSearch()
  }
}

onMounted(() => window.addEventListener('keydown', onGlobalKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onGlobalKeydown))
</script>

<template>
  <div class="flex min-h-screen flex-col lg:pl-16">
    <AppSidebar />
    <AppHeader />
    <main class="flex-1">
      <NuxtPage />
    </main>
    <AppFooter />
    <SearchModal />
  </div>
</template>
