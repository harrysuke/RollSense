/**
 * Shared chrome state so the header and the sidebar switch to their
 * transparent treatment at exactly the same moment.
 *
 * `transparent` is true only on the homepage, before the page is scrolled,
 * where both bars float over the hero photograph.
 */
export function useChromeMode() {
  const scrolled = useState('rollsense-scrolled', () => false)
  const route = useRoute()

  const isHome = computed(() => route.path === '/')
  const transparent = computed(() => isHome.value && !scrolled.value)

  function syncScroll() {
    scrolled.value = window.scrollY > 24
  }

  return { scrolled, isHome, transparent, syncScroll }
}
