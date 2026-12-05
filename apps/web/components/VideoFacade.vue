<script setup lang="ts">
import { Play, VideoOff } from 'lucide-vue-next'
import { formatDuration } from '~/composables/format'

const props = defineProps<{
  externalId: string
  title?: string
  channelName?: string
  startSeconds?: number
  durationSeconds?: number | null
  thumbnailUrl?: string | null
}>()

const playing = ref(false)
const failed = ref(false)
const embedUrl = computed(() =>
  `https://www.youtube-nocookie.com/embed/${encodeURIComponent(props.externalId)}?start=${props.startSeconds || 0}&autoplay=1&rel=0&modestbranding=1`,
)
</script>

<template>
  <div>
    <div class="group relative aspect-video overflow-hidden rounded-xl border border-ink-200 bg-ink-900 dark:bg-slate-900">
      <iframe
        v-if="playing"
        class="absolute inset-0 h-full w-full"
        :src="embedUrl"
        :title="title || 'Technique video'"
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
        allowfullscreen
      />
      <template v-else>
        <img
          v-if="thumbnailUrl && !failed"
          :src="thumbnailUrl"
          :alt="title || 'Video thumbnail'"
          class="h-full w-full object-cover opacity-90 transition duration-300 group-hover:scale-[1.02] group-hover:opacity-100"
          loading="lazy"
          @error="failed = true"
        />
        <div v-else class="flex h-full w-full flex-col items-center justify-center gap-2 bg-gradient-to-br from-ink-800 to-ink-900 text-ink-300 dark:from-slate-800 dark:to-slate-950 dark:text-slate-400">
          <VideoOff :size="26" />
          <span class="text-xs">Preview unavailable</span>
        </div>
        <button
          class="absolute inset-0 grid place-items-center bg-ink-900/10 transition group-hover:bg-ink-900/20 dark:bg-slate-950/20 dark:group-hover:bg-slate-950/35"
          :aria-label="`Play ${title || 'video'}`"
          @click="playing = true"
        >
          <span class="grid h-12 w-12 place-items-center rounded-full bg-white/95 text-rose-600 shadow-lg transition group-hover:scale-105">
            <Play :size="20" fill="currentColor" class="ml-0.5" />
          </span>
        </button>
        <span v-if="startSeconds" class="absolute bottom-2 left-2 rounded-md bg-ink-900/80 px-2 py-1 text-[10px] font-semibold text-white dark:bg-slate-950/80">
          Starts at {{ Math.floor(startSeconds / 60) }}:{{ String(startSeconds % 60).padStart(2, '0') }}
        </span>
        <span v-if="durationSeconds" class="absolute bottom-2 right-2 rounded-md bg-ink-900/80 px-2 py-1 text-[10px] font-semibold text-white dark:bg-slate-950/80">
          {{ formatDuration(durationSeconds) }}
        </span>
      </template>
    </div>
    <p class="mt-2 truncate text-sm font-semibold text-ink-800">{{ title || 'Video reference' }}</p>
    <p class="truncate text-xs text-ink-400">{{ channelName || 'YouTube' }} · privacy-enhanced playback</p>
  </div>
</template>
