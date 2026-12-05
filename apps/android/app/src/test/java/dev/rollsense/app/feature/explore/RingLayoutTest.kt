package dev.rollsense.app.feature.explore

import dev.rollsense.app.core.model.Graph
import dev.rollsense.app.core.model.GraphEdge
import dev.rollsense.app.core.model.GraphNode
import dev.rollsense.app.core.model.TransitionType
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.hypot

/**
 * The layout is deterministic on purpose: same payload → same pixels. These
 * tests are the reason that property is worth paying for.
 */
class RingLayoutTest {

    private fun node(slug: String) = GraphNode(id = "pos-$slug", slug = slug, name = slug, category = "GUARD")

    private fun edge(id: String, from: String, to: String) = GraphEdge(
        id = id,
        source = "pos-$from",
        target = "pos-$to",
        type = TransitionType.SWEEP,
        techniqueSlug = "tech-$id",
        label = id,
    )

    private fun sampleGraph(): Graph = Graph(
        nodes = listOf(
            node("guard"),
            node("mount"),
            node("half-guard"),
            node("back"),
            node("side-control"),
        ),
        edges = listOf(
            edge("a", "guard", "mount"),
            edge("b", "guard", "half-guard"),
            edge("c", "guard", "back"),
            edge("d", "half-guard", "side-control"),
        ),
        truncated = false,
    )

    @Test
    fun `focus sits at the origin`() {
        val layout = RingLayout.layout(sampleGraph(), focusSlug = "guard")
        val focus = requireNotNull(layout.focus)
        assertEquals(0f, focus.x, 0.001f)
        assertEquals(0f, focus.y, 0.001f)
        assertEquals(0, focus.hop)
    }

    @Test
    fun `first hop sits on the base radius`() {
        val layout = RingLayout.layout(sampleGraph(), focusSlug = "guard")
        val hopOne = layout.nodes.filter { it.hop == 1 }
        assertEquals(3, hopOne.size)
        hopOne.forEach { laidOut ->
            assertEquals(104f, hypot(laidOut.x, laidOut.y), 0.01f)
        }
    }

    @Test
    fun `layout is deterministic`() {
        val first = RingLayout.layout(sampleGraph(), focusSlug = "guard")
        val second = RingLayout.layout(sampleGraph(), focusSlug = "guard")
        assertEquals(first.nodes.map { it.node.slug to (it.x to it.y) }, second.nodes.map { it.node.slug to (it.x to it.y) })
    }

    @Test
    fun `nodes on the same ring do not overlap`() {
        val layout = RingLayout.layout(sampleGraph(), focusSlug = "guard")
        val ring = layout.nodes.filter { it.hop == 1 }
        for (i in ring.indices) {
            for (j in i + 1 until ring.size) {
                val distance = hypot(ring[i].x - ring[j].x, ring[i].y - ring[j].y)
                assertTrue("nodes ${ring[i].node.slug} and ${ring[j].node.slug} overlap ($distance)", distance >= 44f)
            }
        }
    }

    @Test
    fun `unknown focus falls back to the first node`() {
        val layout = RingLayout.layout(sampleGraph(), focusSlug = "does-not-exist")
        assertEquals("guard", layout.focus?.node?.slug)
    }

    @Test
    fun `empty graph produces an empty layout`() {
        val layout = RingLayout.layout(Graph(emptyList(), emptyList(), false), focusSlug = "guard")
        assertEquals(null, layout.focus)
        assertTrue(layout.nodes.isEmpty())
        assertTrue(layout.edges.isEmpty())
    }

    @Test
    fun `overflowing ring is reported as truncated`() {
        val many = (1..20).map { node("p$it") }
        val edges = (1..20).map { edge("e$it", "hub", "p$it") }
        val graph = Graph(nodes = listOf(node("hub")) + many, edges = edges, truncated = false)

        val layout = RingLayout.layout(graph, focusSlug = "hub", maxPerRing = 14)

        assertEquals(15, layout.nodes.size) // hub + 14 kept
        assertEquals(6, layout.hiddenCount)
        assertTrue(layout.truncated)
    }
}
