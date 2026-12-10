package dev.rollsense.app.feature.explore

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.rememberTransformableState
import androidx.compose.foundation.gestures.transformable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.sp
import dev.rollsense.app.core.model.GraphNode
import dev.rollsense.app.core.model.TransitionType
import dev.rollsense.app.core.ui.strokeColor
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

private const val NodeRadius = 22f
private const val FocusRadius = 28f

/** Fraction of the viewport the graph may occupy, leaving room for labels. */
private const val FitPadding = 0.78f

/**
 * Renders a [GraphLayout] on a single canvas.
 *
 * The layout emits abstract units around the origin, not pixels, so the canvas
 * fits them to the viewport instead of drawing them at 1:1 — otherwise a
 * 200-unit ring lands in a 1080 px-wide canvas as a tiny knot in the middle.
 *
 * Labels are drawn outside the draw transform, in screen space, and each is
 * placed radially outward from its node. Candidates are tested against the
 * labels already placed and the first collision-free one wins; a label with no
 * free slot is dropped rather than overprinted. Nodes stay tappable either way,
 * so a dropped label costs discoverability, never access.
 *
 * Colour is never the only encoding: each transition type also gets a dash
 * pattern, so the map survives colour blindness and greyscale screenshots.
 */
@Composable
fun GraphCanvas(
    layout: GraphLayout,
    onNodeClick: (GraphNode) -> Unit,
    modifier: Modifier = Modifier,
) {
    val textMeasurer = rememberTextMeasurer()
    val scheme = MaterialTheme.colorScheme

    var scale by remember { mutableFloatStateOf(1f) }
    var offset by remember { mutableStateOf(Offset.Zero) }
    var canvasSize by remember { mutableStateOf(IntSize.Zero) }

    // Fit the layout's bounding box into the viewport once, then let pinch zoom
    // multiply on top of it.
    val fit = remember(layout, canvasSize) { fitScale(layout, canvasSize) }
    val renderScale = fit * scale

    val transformState = rememberTransformableState { zoomChange, panChange, _ ->
        scale = (scale * zoomChange).coerceIn(1f, 3f)
        offset += panChange
    }

    Box(modifier = modifier.fillMaxSize()) {
        Canvas(
            modifier = Modifier
                .fillMaxSize()
                .onSizeChanged { canvasSize = it }
                .transformable(transformState)
                .pointerInput(layout, renderScale, offset) {
                    detectTapGestures { tap ->
                        val center = Offset(size.width / 2f, size.height / 2f)
                        val content = (tap - center - offset) / renderScale
                        val hit = layout.nodes.minByOrNull { node ->
                            (Offset(node.x, node.y) - content).getDistanceSquared()
                        } ?: return@detectTapGestures

                        val distance = (Offset(hit.x, hit.y) - content).getDistance()
                        if (distance <= NodeRadius + 8f) onNodeClick(hit.node)
                    }
                },
        ) {
            val center = Offset(size.width / 2f, size.height / 2f)

            withTransform({
                translate(center.x + offset.x, center.y + offset.y)
                scale(renderScale, renderScale, pivot = Offset.Zero)
            }) {
                layout.edges.forEach { laidOut ->
                    val color = laidOut.edge.type.strokeColor()
                    val path = Path().apply {
                        moveTo(laidOut.from.x, laidOut.from.y)
                        val midX = (laidOut.from.x + laidOut.to.x) / 2f
                        val midY = (laidOut.from.y + laidOut.to.y) / 2f
                        val dx = laidOut.to.x - laidOut.from.x
                        val dy = laidOut.to.y - laidOut.from.y
                        val length = hypot(dx, dy).coerceAtLeast(1f)
                        val bow = 16f + laidOut.curveIndex * 14f
                        val controlX = midX + (-dy / length) * bow
                        val controlY = midY + (dx / length) * bow
                        quadraticTo(controlX, controlY, laidOut.to.x, laidOut.to.y)
                    }
                    drawPath(
                        path = path,
                        color = color,
                        style = Stroke(width = 1.6f, pathEffect = laidOut.edge.type.dashEffect()),
                    )
                    drawArrowHead(laidOut, color)
                }

                layout.nodes.forEach { laidOut ->
                    val isFocus = laidOut.hop == 0
                    val radius = if (isFocus) FocusRadius else NodeRadius
                    val fill = if (isFocus) scheme.primary else scheme.surface
                    val stroke = if (isFocus) scheme.primary else scheme.outline

                    drawCircle(color = fill, radius = radius, center = Offset(laidOut.x, laidOut.y))
                    drawCircle(
                        color = stroke,
                        radius = radius,
                        center = Offset(laidOut.x, laidOut.y),
                        style = Stroke(width = 1.2f),
                    )
                }
            }

            // Labels in screen space: crisp text at a fixed size regardless of
            // how far the geometry had to be scaled to fit.
            val placed = ArrayList<Rect>(layout.nodes.size)
            val viewport = Rect(Offset.Zero, Size(size.width, size.height))

            // Focus first, then nearest hops: when space is contested the
            // closest-to-focus labels win.
            layout.nodes.sortedWith(compareBy({ it.hop }, { it.node.name })).forEach { laidOut ->
                val isFocus = laidOut.hop == 0
                val radius = (if (isFocus) FocusRadius else NodeRadius) * renderScale
                // The focus disc is filled, so its label needs more clearance.
                val gap = if (isFocus) 10f else 6f
                val anchor = Offset(
                    center.x + offset.x + laidOut.x * renderScale,
                    center.y + offset.y + laidOut.y * renderScale,
                )

                val label = textMeasurer.measure(
                    text = laidOut.node.name,
                    style = TextStyle(
                        fontSize = 10.sp,
                        color = if (isFocus) scheme.primary else scheme.onSurface,
                        fontWeight = if (isFocus) FontWeight.Medium else FontWeight.Normal,
                    ),
                )
                val w = label.size.width.toFloat()
                val h = label.size.height.toFloat()

                // Outward first, then the remaining compass points, then the
                // far side — enough candidates for a dense ring.
                val dir = if (isFocus) Offset(0f, 1f) else Offset(cos(laidOut.angle), sin(laidOut.angle))
                val candidates = listOf(
                    dir,
                    Offset(0f, 1f),
                    Offset(0f, -1f),
                    Offset(1f, 0f),
                    Offset(-1f, 0f),
                    Offset(-dir.x, -dir.y),
                )

                val slot = candidates.firstOrNull { candidate ->
                    val length = hypot(candidate.x, candidate.y).coerceAtLeast(0.001f)
                    val ux = candidate.x / length
                    val uy = candidate.y / length
                    val cx = anchor.x + ux * (radius + gap + w / 2f)
                    val cy = anchor.y + uy * (radius + gap + h / 2f)
                    val rect = Rect(
                        Offset(cx - w / 2f, cy - h / 2f),
                        Size(w, h),
                    )
                    // Keep it on screen and clear of labels already drawn.
                    viewport.contains(rect.topLeft) &&
                        viewport.contains(Offset(rect.right, rect.bottom)) &&
                        placed.none { it.overlaps(rect.inflateBy(2f)) }
                } ?: return@forEach

                val length = hypot(slot.x, slot.y).coerceAtLeast(0.001f)
                val cx = anchor.x + slot.x / length * (radius + gap + w / 2f)
                val cy = anchor.y + slot.y / length * (radius + gap + h / 2f)
                val topLeft = Offset(cx - w / 2f, cy - h / 2f)

                // A plate keeps edges from running through the glyphs; without
                // it a label crossing the dense red bundle reads as noise.
                drawRoundRect(
                    color = scheme.surface.copy(alpha = 0.9f),
                    topLeft = Offset(topLeft.x - 3f, topLeft.y - 1f),
                    size = Size(w + 6f, h + 2f),
                    cornerRadius = CornerRadius(4f, 4f),
                )
                drawText(textLayoutResult = label, topLeft = topLeft)
                placed += Rect(topLeft, Size(w, h))
            }
        }
    }
}

/** Scale that makes the layout's bounding box occupy [FitPadding] of the view. */
private fun fitScale(layout: GraphLayout, size: IntSize): Float {
    if (layout.nodes.isEmpty() || size.width == 0 || size.height == 0) return 1f

    var minX = Float.MAX_VALUE
    var minY = Float.MAX_VALUE
    var maxX = -Float.MAX_VALUE
    var maxY = -Float.MAX_VALUE
    layout.nodes.forEach { node ->
        val r = if (node.hop == 0) FocusRadius else NodeRadius
        minX = min(minX, node.x - r)
        minY = min(minY, node.y - r)
        maxX = max(maxX, node.x + r)
        maxY = max(maxY, node.y + r)
    }

    val width = (maxX - minX).coerceAtLeast(1f)
    val height = (maxY - minY).coerceAtLeast(1f)
    return min(
        size.width * FitPadding / width,
        size.height * FitPadding / height,
    ).coerceIn(0.2f, 4f)
}

private fun Rect.inflateBy(by: Float): Rect =
    Rect(left - by, top - by, right + by, bottom + by)

private fun androidx.compose.ui.graphics.drawscope.DrawScope.drawArrowHead(
    laidOut: LaidOutEdge,
    color: Color,
) {
    val dx = laidOut.to.x - laidOut.from.x
    val dy = laidOut.to.y - laidOut.from.y
    val angle = atan2(dy, dx)
    val radius = if (laidOut.to.hop == 0) FocusRadius else NodeRadius
    val tip = Offset(
        laidOut.to.x - cos(angle) * radius,
        laidOut.to.y - sin(angle) * radius,
    )
    val wing = 7f
    val spread = 0.42f
    val path = Path().apply {
        moveTo(tip.x, tip.y)
        lineTo(tip.x - cos(angle - spread) * wing, tip.y - sin(angle - spread) * wing)
        lineTo(tip.x - cos(angle + spread) * wing, tip.y - sin(angle + spread) * wing)
        close()
    }
    drawPath(path, color)
}

/** Second encoding channel: colour alone is not accessible. */
fun TransitionType.dashEffect(): PathEffect? = when (this) {
    TransitionType.PASS -> PathEffect.dashPathEffect(floatArrayOf(10f, 6f))
    TransitionType.ESCAPE -> PathEffect.dashPathEffect(floatArrayOf(2f, 5f))
    TransitionType.TRANSITION -> PathEffect.dashPathEffect(floatArrayOf(14f, 5f, 2f, 5f))
    else -> null
}
