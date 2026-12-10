package dev.rollsense.app.feature.explore

import dev.rollsense.app.core.model.Graph
import dev.rollsense.app.core.model.GraphEdge
import dev.rollsense.app.core.model.GraphNode
import kotlin.math.PI
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.sin

/**
 * Deterministic focus+ring layout.
 *
 * Why not a force simulation: a 390 dp viewport cannot show a 200-node hairball,
 * and a physics layout is neither reproducible (screenshot tests) nor cheap
 * enough to run on every recomposition. Here the focus sits at the origin, each
 * hop is a ring, and ordering within a ring follows the barycentre of already
 * placed parents — the same sweep a layered graph drawer uses.
 *
 * Pure Kotlin, no Android imports, so it is unit-testable without Robolectric.
 */

data class LaidOutNode(
    val node: GraphNode,
    val hop: Int,
    val x: Float,
    val y: Float,
    val angle: Float,
)

data class LaidOutEdge(
    val edge: GraphEdge,
    val from: LaidOutNode,
    val to: LaidOutNode,
    /** Parallel edges between the same pair get 0, 1, 2… so both stay visible. */
    val curveIndex: Int,
)

data class GraphLayout(
    val focus: LaidOutNode?,
    val nodes: List<LaidOutNode>,
    val edges: List<LaidOutEdge>,
    val truncated: Boolean,
    /** Nodes that existed but were dropped by [RingLayout.maxPerRing]. */
    val hiddenCount: Int,
)

object RingLayout {

    fun layout(
        graph: Graph,
        focusSlug: String,
        radiusBase: Float = 104f,
        radiusStep: Float = 96f,
        // Node diameter is 44f in GraphCanvas; 48 keeps a visible gap.
        minArcGap: Float = 48f,
        maxPerRing: Int = 14,
        maxHops: Int = 3,
    ): GraphLayout {
        if (graph.nodes.isEmpty()) {
            return GraphLayout(null, emptyList(), emptyList(), graph.truncated, 0)
        }

        val bySlug = graph.nodes.associateBy { it.slug }
        val slugById = graph.nodes.associate { it.id to it.slug }
        val focusNode = bySlug[focusSlug] ?: graph.nodes.first()
        val focus = LaidOutNode(focusNode, hop = 0, x = 0f, y = 0f, angle = 0f)

        // Undirected adjacency: the neighbourhood of a position includes how you
        // arrive as well as where you can go. Edge direction is still drawn.
        val adjacency = HashMap<String, MutableList<String>>()
        for (edge in graph.edges) {
            val from = slugById[edge.source] ?: edge.source
            val to = slugById[edge.target] ?: edge.target
            if (from == to) continue
            adjacency.getOrPut(from) { mutableListOf() } += to
            adjacency.getOrPut(to) { mutableListOf() } += from
        }

        // BFS levels.
        val level = mutableMapOf(focusNode.slug to 0)
        var frontier = listOf(focusNode.slug)
        var hop = 0
        while (frontier.isNotEmpty() && hop < maxHops) {
            val next = mutableListOf<String>()
            for (slug in frontier) {
                for (neighbour in adjacency[slug].orEmpty()) {
                    if (level.containsKey(neighbour)) continue
                    level[neighbour] = hop + 1
                    next += neighbour
                }
            }
            frontier = next
            hop++
        }

        val placed = LinkedHashMap<String, LaidOutNode>()
        placed[focus.node.slug] = focus
        var hidden = 0

        for (currentHop in 1..maxHops) {
            val ringSlugs = level.filterValues { it == currentHop }.keys.toList()
            if (ringSlugs.isEmpty()) continue

            // Desired angle: mean direction of parents already on the canvas.
            val desired = ringSlugs.map { slug ->
                val parentAngles = adjacency[slug].orEmpty()
                    .mapNotNull { placed[it]?.angle }
                // Explicitly Float: mixing Double.NaN with a Float branch widens
                // the type to a Number intersection, and cos()/sin() would then
                // resolve to their Double overloads.
                val angle: Float = if (parentAngles.isEmpty()) {
                    Float.NaN
                } else {
                    // Circular mean, so parents at ±179° do not average to 0°.
                    val sx = parentAngles.sumOf { cos(it.toDouble()) }
                    val sy = parentAngles.sumOf { sin(it.toDouble()) }
                    atan2(sy, sx).toFloat()
                }
                slug to angle
            }.sortedWith(compareBy({ it.second.isNaN() }, { it.second }, { it.first }))

            val kept = desired.take(maxPerRing)
            hidden += desired.size - kept.size
            if (kept.isEmpty()) continue

            val count = kept.size
            val radius = max(radiusBase + (currentHop - 1) * radiusStep, count * minArcGap / (2f * PI.toFloat()))
            val start = kept.first().second.takeUnless { it.isNaN() } ?: 0f
            val step = (2f * PI.toFloat()) / count

            kept.forEachIndexed { index, (slug, _) ->
                val angle = start + index * step
                val node = bySlug[slug] ?: return@forEachIndexed
                placed[slug] = LaidOutNode(
                    node = node,
                    hop = currentHop,
                    x = cos(angle) * radius,
                    y = sin(angle) * radius,
                    angle = angle,
                )
            }
        }

        // Edges whose both ends survived, with a parallel-edge index.
        val pairCounts = HashMap<String, Int>()
        val laidOutEdges = ArrayList<LaidOutEdge>()
        for (edge in graph.edges) {
            val fromSlug = slugById[edge.source] ?: edge.source
            val toSlug = slugById[edge.target] ?: edge.target
            val from = placed[fromSlug] ?: continue
            val to = placed[toSlug] ?: continue
            val key = listOf(fromSlug, toSlug).sorted().joinToString("|")
            val index = pairCounts.getOrDefault(key, 0)
            pairCounts[key] = index + 1
            laidOutEdges += LaidOutEdge(edge, from, to, index)
        }

        return GraphLayout(
            focus = focus,
            nodes = placed.values.toList(),
            edges = laidOutEdges,
            truncated = graph.truncated || hidden > 0,
            hiddenCount = hidden,
        )
    }
}
