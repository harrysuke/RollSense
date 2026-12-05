<script setup lang="ts">
import { Compass, Home } from 'lucide-vue-next'

defineProps<{ error: { statusCode: number; statusMessage?: string; message?: string } }>()
</script>

<template>
  <div class="mx-auto grid min-h-[60vh] max-w-lg place-items-center px-4 text-center">
    <div>
      <Compass :size="40" class="mx-auto text-brand-400" />
      <p class="mt-5 font-display text-5xl font-extrabold text-ink-900">{{ error.statusCode }}</p>
      <h1 class="mt-2 font-display text-xl font-bold text-ink-800">{{ error.statusMessage || 'Page not found' }}</h1>
      <p class="mt-2 text-sm text-ink-500">{{ error.message || 'This route does not exist in the RollSense encyclopedia.' }}</p>
      <NuxtLink to="/" class="btn-primary mt-6"><Home :size="15" /> Back to the map</NuxtLink>
    </div>
  </div>
</template>
