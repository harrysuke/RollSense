<script setup lang="ts">
import '@xyflow/vue/dist/style.css'
import { VueFlow, Background, Controls, MiniMap, MarkerType, Position, Handle } from '@xyflow/vue'
import dagre from 'dagre'
import { humanize } from '~/composables/format'
import { useTheme } from '~/composables/useTheme'

interface GraphNode { id: string; slug: string; name: string; category: string }
interface GraphEdge {
  id: string; source: string; target: string; type: string
  label: string; technique_slug: string; technique_id: string
}
interface GraphPayload {
  nodes: GraphNode[]
  edges: GraphEdge[]
  truncated: boolean
  applied_filters: Record<string, any>
}

const props = defineProps<{ graph: GraphPayload }>()
const emit = defineEmits<{
  selectEdge: [edge: GraphEdge]
  selectNode: [node: GraphNode]
}>()

const { resolved } = useTheme()
// Vue Flow paints these inline, so they need to follow the active theme too.
const flowColors = computed(() => resolved.value === 'dark'
  ? { dot: '#334155', label: '#d4deeb', labelBg: '#0c1220', minimap: '#3730a3', mask: 'rgba(12,18,32,0.7)' }
  : { dot: '#cbd5e1', label: '#334155', labelBg: '#ffffff', minimap: '#c7d2fe', mask: 'rgba(241,245,249,0.7)' })

const edgeColors: Record<string, string> = {
  SUBMISSION: '#e11d48', SWEEP: '#059669', PASS: '#0284c7', ESCAPE: '#d97706',
  TAKEDOWN: '#7c3aed', THROW: '#7c3aed', PIN: '#4f46e5', TRANSITION: '#0d9488',
}

const layout = computed(() => {
  const g = new dagre.graphlib.Graph()
  g.setGraph({ rankdir: 'LR', nodesep: 46, ranksep: 190, marginx: 48, marginy: 48 })
  g.setDefaultEdgeLabel(() => ({}))
  for (const node of props.graph.nodes) g.setNode(node.id, { width: 196, height: 74 })
  for (const edge of props.graph.edges) g.setEdge(edge.source, edge.target)
  dagre.layout(g)

  const nodes = props.graph.nodes.map((node) => {
    const laid = g.node(node.id) || { x: 0, y: 0 }
    return {
      id: node.id,
      type: 'position',
      position: { x: laid.x - 98, y: laid.y - 37 },
      data: node,
      sourcePosition: Position.Right,
      targetPosition: Position.Left,
    }
  })
  const edges = props.graph.edges.map((edge) => {
    const color = edgeColors[edge.type] || '#64748b'
    return {
      id: edge.id,
      source: edge.source,
      target: edge.target,
      type: 'smoothstep',
      label: edge.label,
      data: edge,
      style: { stroke: color, strokeWidth: 2 },
      labelStyle: { fill: flowColors.value.label, fontSize: 10, fontWeight: 600 },
      labelBgStyle: { fill: flowColors.value.labelBg, fillOpacity: 0.94 },
      labelBgPadding: [6, 3] as [number, number],
      labelBgBorderRadius: 5,
      markerEnd: { type: MarkerType.ArrowClosed, color, width: 16, height: 16 },
    }
  })
  return { nodes, edges }
})

function onEdgeClick(event: { edge: any }) {
  if (event.edge?.data) emit('selectEdge', event.edge.data as GraphEdge)
}

function onNodeClick(event: { node: any }) {
  if (event.node?.data) emit('selectNode', event.node.data as GraphNode)
}
</script>

<template>
  <div class="h-full w-full">
    <VueFlow
      :nodes="layout.nodes"
      :edges="layout.edges"
      :fit-view-on-init="true"
      :min-zoom="0.25"
      :max-zoom="1.8"
      :default-edge-options="{ type: 'smoothstep' }"
      :nodes-draggable="true"
      :elements-selectable="true"
      class="rounded-2xl border border-ink-200 bg-ink-50"
      @edge-click="onEdgeClick"
      @node-click="onNodeClick"
    >
      <Background variant="dots" :gap="20" :size="1.2" :color="flowColors.dot" />
      <Controls position="bottom-left" />
      <MiniMap position="bottom-right" pannable zoomable :node-color="flowColors.minimap" :mask-color="flowColors.mask" />

      <template #node-position="slotProps">
        <div class="w-[196px] rounded-xl border border-ink-200 bg-white px-3 py-2.5 shadow-sm transition hover:border-brand-300 hover:shadow-card">
          <!-- Without these handles Vue Flow has nothing to anchor an edge to,
               so every graph renders nodes but no arrows. They stay invisible:
               the drawn arrows already imply the connection. -->
          <Handle type="target" :position="Position.Left" class="!border-0 !bg-transparent !opacity-0 !w-1 !h-1" />
          <Handle type="source" :position="Position.Right" class="!border-0 !bg-transparent !opacity-0 !w-1 !h-1" />
          <div class="flex items-center gap-2">
            <span class="grid h-7 w-7 shrink-0 place-items-center rounded-lg bg-brand-50 text-[11px] font-bold text-brand-700">
              {{ (slotProps.data?.name || '?').charAt(0) }}
            </span>
            <div class="min-w-0">
              <p class="truncate text-xs font-bold text-ink-800">{{ slotProps.data?.name }}</p>
              <p class="truncate text-[10px] font-semibold uppercase tracking-wide text-ink-400">
                {{ humanize(slotProps.data?.category) }}
              </p>
            </div>
          </div>
        </div>
      </template>
    </VueFlow>
  </div>
</template>
