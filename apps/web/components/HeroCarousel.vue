<script setup lang="ts">
import { ArrowRight, ChevronLeft, ChevronRight, Pause, Play } from 'lucide-vue-next'

interface Slide {
  src: string
  alt: string
  eyebrow: string
  title: string
  body: string
  to: string
  cta: string
}

/** Black and white, AI-original photography in /public/images/carousel (no third-party licences). */
const slides: Slide[] = [
  {
    src: '/images/carousel/gi-back-control.jpg',
    alt: 'Two Brazilian jiu-jitsu practitioners in white gis grappling on a mat, one applying a rear naked choke from back control.',
    eyebrow: 'Gi · IBJJF',
    title: 'Every roll has a route.',
    body: 'Map the transitions behind every technique — sweeps, passes, escapes, takedowns and finishes — on one typed graph.',
    to: '/explore',
    cta: 'Explore the graph',
  },
  {
    src: '/images/carousel/no-gi-sweep.jpg',
    alt: 'Two no-gi grapplers in rash guards on a mat, one sweeping from open guard under bright gym lights.',
    eyebrow: 'No-gi · ADCC',
    title: 'Same map, different clothes.',
    body: 'Gi and no-gi share one canonical record set, so the same position resolves to the same reviewed entry.',
    to: '/techniques',
    cta: 'Browse techniques',
  },
  {
    src: '/images/carousel/gi-black-belt.jpg',
    alt: 'Close-up of a black belt tied around the waist of a white Brazilian jiu-jitsu gi.',
    eyebrow: 'Belt syllabus',
    title: 'Progress you can actually read.',
    body: 'Tie techniques to belt categories and rule sets, then follow the syllabus from white belt to black belt.',
    to: '/belts',
    cta: 'See belt progression',
  },
  {
    src: '/images/carousel/no-gi-triangle.jpg',
    alt: 'Two no-gi grapplers entangled in a closed guard on a competition mat, arms locked in a triangle.',
    eyebrow: 'Reviewed data',
    title: 'Nothing unreviewed goes live.',
    body: 'Community claims stay in a moderation queue with provenance intact until a moderator promotes them.',
    to: '/moderation',
    cta: 'View the review queue',
  },
  {
    src: '/images/carousel/gi-belt-rack.jpg',
    alt: 'Folded white gis on a wooden gym bench next to a rack of hanging black belts.',
    eyebrow: 'Alias search',
    title: 'Find it by any name you know.',
    body: 'English, Portuguese and Japanese names, synonyms and common misspellings all resolve to one reviewed record.',
    to: '/search',
    cta: 'Search the archive',
  },
]

const active = ref(0)
const paused = ref(false)
const reducedMotion = ref(false)
let timer: ReturnType<typeof setInterval> | null = null

const current = computed(() => slides[active.value]!)

function goTo(index: number) {
  active.value = (index + slides.length) % slides.length
}
function next() {
  goTo(active.value + 1)
}
function prev() {
  goTo(active.value - 1)
}

function stopTimer() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}
function startTimer() {
  stopTimer()
  if (paused.value || reducedMotion.value) return
  timer = setInterval(next, 7000)
}
function togglePlay() {
  paused.value = !paused.value
}

function onKeydown(event: KeyboardEvent) {
  if (event.key === 'ArrowRight') {
    event.preventDefault()
    next()
  } else if (event.key === 'ArrowLeft') {
    event.preventDefault()
    prev()
  }
}

onMounted(() => {
  reducedMotion.value = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  startTimer()
})
onBeforeUnmount(stopTimer)
watch(paused, (value) => (value ? stopTimer() : startTimer()))
</script>

<template>
  <section
    class="relative -mt-16 isolate overflow-hidden bg-ink-900 lg:-ml-16"
    role="region"
    aria-roledescription="carousel"
    aria-label="RollSense highlights"
    tabindex="0"
    @keydown="onKeydown"
    @mouseenter="stopTimer"
    @mouseleave="startTimer"
    @focusin="stopTimer"
    @focusout="startTimer"
  >
    <!-- Slides -->
    <div class="relative h-[560px] w-full sm:h-[620px] lg:h-[660px]">
      <div
        v-for="(slide, index) in slides"
        :key="slide.src"
        class="absolute inset-0 transition-opacity duration-700 ease-out"
        :class="index === active ? 'z-10 opacity-100' : 'z-0 opacity-0'"
        role="group"
        aria-roledescription="slide"
        :aria-label="`${index + 1} of ${slides.length}`"
        :aria-hidden="index === active ? undefined : 'true'"
      >
        <img
          :src="slide.src"
          :alt="slide.alt"
          :loading="index === 0 ? 'eager' : 'lazy'"
          :fetchpriority="index === 0 ? 'high' : 'auto'"
          decoding="async"
          class="h-full w-full object-cover transition-transform duration-[9000ms] ease-out"
          :class="index === active ? 'scale-[1.06]' : 'scale-100'"
        >
      </div>

      <!-- Readability scrim + page blend -->
      <div class="pointer-events-none absolute inset-0 z-20 bg-gradient-to-r from-ink-950/94 via-ink-950/74 to-ink-950/45" />
      <div class="pointer-events-none absolute inset-x-0 bottom-0 z-20 h-16 bg-gradient-to-t from-ink-50 to-transparent dark:from-ink-100" />

      <!-- Copy: the inner container keeps the same alignment as the rest of
           the page, while the photograph behind it runs under the icon rail. -->
      <div class="relative z-30 h-full lg:ml-16">
        <div class="mx-auto flex h-full max-w-7xl items-end px-4 pb-28 pt-16 sm:items-center sm:px-6 sm:pb-0 lg:px-8">
          <Transition name="slide-copy" mode="out-in">
            <div :key="active" class="max-w-xl">
              <p class="text-xs font-bold uppercase tracking-widest text-white/80 drop-shadow-[0_1px_8px_rgba(2,6,23,0.65)]">{{ current.eyebrow }}</p>
              <h1 class="mt-4 font-display text-4xl font-extrabold leading-[1.06] tracking-tight text-white drop-shadow-[0_2px_16px_rgba(2,6,23,0.6)] sm:text-5xl lg:text-6xl">
                {{ current.title }}
              </h1>
              <p class="mt-5 max-w-lg text-base leading-8 text-white/85 drop-shadow-[0_1px_10px_rgba(2,6,23,0.7)]">{{ current.body }}</p>
              <NuxtLink
                :to="current.to"
                class="mt-8 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-semibold text-ink-900 shadow-float transition hover:bg-ink-100"
              >
                {{ current.cta }} <ArrowRight :size="16" />
              </NuxtLink>
            </div>
          </Transition>
        </div>
      </div>
    </div>

    <!-- Controls -->
    <div class="absolute bottom-16 left-0 right-0 z-30 lg:left-16">
      <div class="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <div class="flex items-center gap-2" role="tablist" aria-label="Choose slide">
          <button
            v-for="(slide, index) in slides"
            :key="slide.src"
            type="button"
            role="tab"
            class="h-1.5 rounded-full transition-all duration-300"
            :class="index === active ? 'w-8 bg-white' : 'w-4 bg-white/40 hover:bg-white/70'"
            :aria-selected="index === active"
            :aria-label="`Show slide ${index + 1}: ${slide.eyebrow}`"
            @click="goTo(index)"
          />
        </div>

        <div class="flex items-center gap-2">
          <span class="mr-1 hidden text-xs font-semibold tabular-nums text-white/60 sm:inline">
            {{ String(active + 1).padStart(2, '0') }} / {{ String(slides.length).padStart(2, '0') }}
          </span>
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-full border border-white/20 bg-ink-950/45 text-white backdrop-blur-sm transition hover:bg-ink-950/70"
            :aria-label="paused ? 'Play slideshow' : 'Pause slideshow'"
            @click="togglePlay"
          >
            <Play v-if="paused" :size="15" />
            <Pause v-else :size="15" />
          </button>
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-full border border-white/20 bg-ink-950/45 text-white backdrop-blur-sm transition hover:bg-ink-950/70"
            aria-label="Previous slide"
            @click="prev"
          >
            <ChevronLeft :size="17" />
          </button>
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-full border border-white/20 bg-ink-950/45 text-white backdrop-blur-sm transition hover:bg-ink-950/70"
            aria-label="Next slide"
            @click="next"
          >
            <ChevronRight :size="17" />
          </button>
        </div>
      </div>
    </div>

    <p class="sr-only" aria-live="polite">Slide {{ active + 1 }} of {{ slides.length }}: {{ current.title }}</p>
  </section>
</template>

<style scoped>
.slide-copy-enter-active,
.slide-copy-leave-active {
  transition: opacity 0.4s ease, transform 0.4s ease;
}
.slide-copy-enter-from {
  opacity: 0;
  transform: translateY(14px);
}
.slide-copy-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
