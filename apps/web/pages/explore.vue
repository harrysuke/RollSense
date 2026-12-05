<script setup lang="ts">
import { ArrowRight, Check, Clipboard, GitBranch, Info, Route, X } from 'lucide-vue-next'
import { humanize, typeColor } from '~/composables/format'

useHead({ title: 'Graph explorer' })

interface GraphNode { id: string; slug: string; name: string; category: string }
interface GraphEdge {
  id: string; source: string; target: string; type: string
  label: string; technique_slug: string; technique_id: string
}
interface GraphPayload {
  nodes: GraphNode[]; edges: GraphEdge[]; truncated: boolean
  applied_filters: Record<string, any>
}

const route = useRoute()
const router = useRouter()
const api = useApi()

function csv(key: string): string[] {
  const raw = route.query[key]
  return (Array.isArray(raw) ? raw.join(',') : String(raw || '')).split(',').map((v) => v.trim()).filter(Boolean)
}

const from = computed(() => typeof route.query.from === 'string' && route.query.from ? route.query.from : 'open-guard')
const to = computed(() => typeof route.query.to === 'string' ? route.query.to : '')
const depth = computed(() => Math.min(5, Math.max(1, Number(route.query.depth) || 2)))
const types = computed(() => csv('types'))
const styles = computed(() => csv('styles'))

function patchQuery(patch: Record<string, string | number | string[] | undefined>) {
  const query: Record<string, string> = {}
  for (const [key, value] of Object.entries(route.query)) {
    if (typeof value === 'string') query[key] = value
  }
  for (const [key, value] of Object.entries(patch)) {
    if (value === undefined || (Array.isArray(value) && !value.length) || value === '') delete query[key]
    else query[key] = Array.isArray(value) ? value.join(',') : String(value)
  }
  router.push({ query })
}

const { data: positionsData } = await useApiFetch<{ positions: GraphNode[] }>('/v1/positions?limit=100', {
  default: () => ({ positions: [] }),
})
const positions = computed(() => positionsData.value?.positions || [])

const graphUrl = computed(() => {
  const params = new URLSearchParams({ from: from.value, depth: String(depth.value) })
  if (to.value) params.set('to', to.value)
  if (types.value.length) params.set('types', types.value.join(','))
  if (styles.value.length) params.set('styles', styles.value.join(','))
  return `/v1/graph?${params.toString()}`
})
const { data: graph, pending, error, refresh } = await useApiFetch<GraphPayload>(graphUrl, {
  watch: [graphUrl],
  default: () => ({ nodes: [], edges: [], truncated: false, applied_filters: {} }),
})

const pathUrl = computed(() => `/v1/paths?from=${encodeURIComponent(from.value)}&to=${encodeURIComponent(to.value || 'back-control')}&max_hops=3`)
const { data: paths } = await useApiFetch<{ paths: Array<{ depth: number; steps: Array<{ technique: string; technique_slug: string; from: string; to: string; type: string }> }> }>(pathUrl, {
  watch: [pathUrl],
  default: () => ({ paths: [] }),
})

const selected = ref<GraphEdge | null>(null)
const technique = ref<any | null>(null)
const drawerLoading = ref(false)
const copied = ref(false)

watch(() => selected.value?.technique_slug, async (slug) => {
  if (!slug) { technique.value = null; return }
  drawerLoading.value = true
  try {
    technique.value = await api(`/v1/techniques/${encodeURIComponent(slug)}`)
  } catch {
    technique.value = null
  } finally {
    drawerLoading.value = false
  }
})

function onNode(node: GraphNode) {
  if (node.slug !== from.value) patchQuery({ from: node.slug, to: '' })
}

function copyLink() {
  if (typeof window === 'undefined' || !navigator.clipboard) return
  navigator.clipboard.writeText(window.location.href).then(() => {
    copied.value = true
    setTimeout(() => { copied.value = false }, 1800)
  }).catch(() => { copied.value = false })
}

const legend = [
  { type: 'SUBMISSION', color: '#e11d48' }, { type: 'SWEEP', color: '#059669' },
  { type: 'PASS', color: '#0284c7' }, { type: 'ESCAPE', color: '#d97706' },
  { type: 'TAKEDOWN', color: '#7c3aed' }, { type: 'PIN', color: '#4f46e5' },
  { type: 'TRANSITION', color: '#0d9488' },
]
const transitionTypes = ['SWEEP', 'PASS', 'SUBMISSION', 'ESCAPE', 'TAKEDOWN', 'THROW', 'PIN', 'RECOVERY', 'TRANSITION']
const styleOptions = ['BJJ', 'ANY', 'JUDO', 'SAMBO', 'CATCH', 'LUTA_LIVRE', 'MUAY_THAI', 'KYOKUSHIN', 'WRESTLING']
</script>

<template>
  <div class="mx-auto max-w-[1600px] px-4 py-8 sm:px-6 lg:px-8">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <p class="text-xs font-bold uppercase tracking-widest text-brand-600">Typed knowledge graph</p>
        <h1 class="section-title mt-2">Follow the transitions</h1>
        <p class="mt-2 max-w-2xl text-sm text-ink-500">
          Each arrow is a reviewed technique moving between two positions. Click an arrow for the technique, or a node to re-root the map.
        </p>
      </div>
      <button class="btn-secondary" @click="copyLink">
        <Check v-if="copied" :size="15" class="text-emerald-600 dark:text-emerald-400" />
        <Clipboard v-else :size="15" />
        {{ copied ? 'Link copied' : 'Copy shareable link' }}
      </button>
    </div>

    <div class="card mt-6 flex flex-wrap items-end gap-4 p-4">
      <div class="min-w-[180px] flex-1">
        <label class="label">Starting position</label>
        <select class="input" :value="from" @change="patchQuery({ from: ($event.target as HTMLSelectElement).value, to: '' })">
          <option v-for="position in positions" :key="position.id" :value="position.slug">{{ position.name }}</option>
        </select>
      </div>
      <div class="min-w-[180px] flex-1">
        <label class="label">Destination (optional)</label>
        <select class="input" :value="to" @change="patchQuery({ to: ($event.target as HTMLSelectElement).value })">
          <option value="">Anywhere</option>
          <option v-for="position in positions" :key="position.id" :value="position.slug">{{ position.name }}</option>
        </select>
      </div>
      <div class="w-28">
        <label class="label">Depth</label>
        <select class="input" :value="depth" @change="patchQuery({ depth: ($event.target as HTMLSelectElement).value })">
          <option v-for="n in 5" :key="n" :value="n">{{ n }} hop{{ n > 1 ? 's' : '' }}</option>
        </select>
      </div>
      <button class="btn-secondary h-[42px]" @click="refresh">Redraw</button>
    </div>

    <div class="card mt-3 flex flex-wrap gap-x-6 gap-y-3 p-4">
      <div class="flex flex-wrap items-center gap-1.5">
        <span class="label mb-0 mr-1">Edge type</span>
        <button
          v-for="type in transitionTypes"
          :key="type"
          class="chip py-0.5"
          :class="types.includes(type) ? 'chip-active' : 'hover:border-brand-200'"
          @click="patchQuery({ types: types.includes(type) ? types.filter((t) => t !== type) : [...types, type] })"
        >{{ humanize(type) }}</button>
      </div>
      <div class="flex flex-wrap items-center gap-1.5">
        <span class="label mb-0 mr-1">Style</span>
        <button
          v-for="style in styleOptions"
          :key="style"
          class="chip py-0.5"
          :class="styles.includes(style) ? 'chip-active' : 'hover:border-brand-200'"
          @click="patchQuery({ styles: styles.includes(style) ? styles.filter((s) => s !== style) : [...styles, style] })"
        >{{ humanize(style) }}</button>
      </div>
    </div>

    <div class="mt-6 grid gap-5 xl:grid-cols-[1fr_320px]">
      <div class="card overflow-hidden">
        <div class="flex flex-wrap items-center justify-between gap-2 border-b border-ink-100 px-4 py-3 text-xs text-ink-500">
          <span>
            <strong class="font-bold text-ink-800">{{ graph?.nodes?.length || 0 }}</strong> positions ·
            <strong class="font-bold text-ink-800">{{ graph?.edges?.length || 0 }}</strong> transitions
            <span v-if="graph?.truncated" class="badge ml-2 bg-amber-50 text-amber-700">truncated</span>
          </span>
          <span class="flex flex-wrap items-center gap-2">
            <span v-for="item in legend" :key="item.type" class="inline-flex items-center gap-1">
              <span class="h-2 w-2 rounded-full" :style="{ background: item.color }" />{{ humanize(item.type) }}
            </span>
          </span>
        </div>
        <div v-if="error" class="grid h-[560px] place-items-center text-sm text-rose-600 dark:text-rose-400">Could not load the graph.</div>
        <div v-else-if="pending && !graph?.edges?.length" class="grid h-[560px] place-items-center text-sm text-ink-400">Layout in progress…</div>
        <div v-else class="h-[560px] w-full">
          <ClientOnly>
            <GraphCanvas :graph="graph" @select-edge="selected = $event" @select-node="onNode" />
            <template #fallback><div class="grid h-full place-items-center text-sm text-ink-400">Loading graph canvas…</div></template>
          </ClientOnly>
        </div>
      </div>

      <aside class="space-y-4">
        <div class="card p-5">
          <h2 class="flex items-center gap-2 font-display text-base font-bold text-ink-900"><Route :size="17" class="text-brand-600" /> Position-to-position paths</h2>
          <template v-if="to">
            <p v-if="!paths?.paths?.length" class="mt-3 text-sm text-ink-500">
              No route of up to 3 hops from <strong>{{ from }}</strong> to <strong>{{ to }}</strong> with the current dataset.
            </p>
            <div v-for="(path, index) in paths?.paths?.slice(0, 3)" :key="index" class="mt-4 rounded-xl border border-ink-200 bg-ink-50/60 p-3">
              <p class="mb-2 text-[11px] font-bold uppercase tracking-wider text-ink-400">Route {{ index + 1 }} · {{ path.depth }} hop{{ path.depth > 1 ? 's' : '' }}</p>
              <ol class="space-y-2">
                <li v-for="(step, stepIndex) in path.steps" :key="stepIndex" class="text-xs">
                  <NuxtLink :to="`/techniques/${step.technique_slug}`" class="font-semibold text-brand-700 hover:underline">{{ step.technique }}</NuxtLink>
                  <span class="badge ml-1 border" :class="typeColor(step.type)">{{ humanize(step.type) }}</span>
                  <p class="mt-0.5 text-ink-500">{{ humanize(step.from.replace(/-/g, ' ')) }} → {{ humanize(step.to.replace(/-/g, ' ')) }}</p>
                </li>
              </ol>
            </div>
          </template>
          <p v-else class="mt-3 flex gap-2 text-sm leading-6 text-ink-500">
            <Info :size="15" class="mt-0.5 shrink-0 text-ink-400" />
            Choose a destination above to compute reviewed routes between two positions.
          </p>
        </div>

        <div class="card p-5">
          <h2 class="font-display text-base font-bold text-ink-900">Graph legend</h2>
          <p class="mt-2 text-xs leading-6 text-ink-500">
            Node boxes are guarded positions. Coloured arrows are transition types. Labels name the technique that creates the transition.
          </p>
          <NuxtLink :to="`/positions/${from}`" class="btn-secondary mt-4 w-full">
            View {{ from.replace(/-/g, ' ') }} <ArrowRight :size="15" />
          </NuxtLink>
        </div>
      </aside>
    </div>

    <TechniqueDrawer :technique="technique" :loading="drawerLoading" @close="selected = null" />
  </div>
</template>
