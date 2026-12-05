const searchOpen = ref(false)

/** Global state for the command-palette style search overlay. */
export function useSearchModal() {
  function open() {
    searchOpen.value = true
  }

  function close() {
    searchOpen.value = false
  }

  function toggle() {
    searchOpen.value = !searchOpen.value
  }

  return {
    isOpen: computed(() => searchOpen.value),
    open,
    close,
    toggle,
  }
}
