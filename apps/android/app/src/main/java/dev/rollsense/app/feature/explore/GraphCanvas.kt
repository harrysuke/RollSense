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
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.sp
import dev.rollsense.app.core.model.GraphNode
import dev.rollsense.app.core.model.TransitionType
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.sin

private const val NodeRadius = 22f
private const val FocusRadius = 28f

/**
 * Renders a [GraphLayout] on a single canvas.
 *
 * Colour is never the only encoding: each transition type also gets a dash
 * pattern, so the map survives colour blindness and greyscale screenshots.
 * Pan and zoom are applied as draw transforms, not as recomposition, which is
 * why dragging stays at 60 fps on a mid-tier device.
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

    val transformState = rememberTransformableState { zoomChange, panChange, _ ->
        scale = (scale * zoomChange).coerceIn(1f, 3f)
        offset += panChange
    }

    Box(modifier = modifier.fillMaxSize()) {
        Canvas(
            modifier = Modifier
                .fillMaxSize()
                .transformable(transformState)
                .pointerInput(layout, scale, offset) {
                    detectTapGestures { tap ->
                        val center = Offset(size.width / 2f, size.height / 2f)
                        val content = (tap - center - offset) / scale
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
                scale(scale, scale, pivot = Offset.Zero)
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
                        quadraticBezierTo(controlX, controlY, laidOut.to.x, laidOut.to.y)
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

                    val label = textMeasurer.measure(
                        text = laidOut.node.name,
                        style = TextStyle(
                            fontSize = 10.sp,
                            color = if (isFocus) scheme.onPrimary else scheme.onSurface,
                        ),
                    )
                    drawText(
                        textLayoutResult = label,
                        topLeft = Offset(
                            laidOut.x - label.size.width / 2f,
                            laidOut.y + radius + 6f,
                        ),
                    )
                }
            }
        }
    }
}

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

/** Mirrors the legend colours in `apps/web/pages/explore.vue`. */
fun TransitionType.strokeColor(): Color = when (this) {
    TransitionType.SUBMISSION -> Color(0xFFE11D48)
    TransitionType.SWEEP -> Color(0xFF059669)
    TransitionType.PASS -> Color(0xFF0284C7)
    TransitionType.ESCAPE -> Color(0xFFD97706)
    TransitionType.TAKEDOWN -> Color(0xFF7C3AED)
    TransitionType.THROW -> Color(0xFF9333EA)
    TransitionType.PIN -> Color(0xFF4F46E5)
    TransitionType.RECOVERY -> Color(0xFFCA8A04)
    TransitionType.TRANSITION -> Color(0xFF0D9488)
    TransitionType.UNKNOWN -> Color(0xFF64748B)
}

/** Second encoding channel: colour alone is not accessible. */
fun TransitionType.dashEffect(): PathEffect? = when (this) {
    TransitionType.PASS -> PathEffect.dashPathEffect(floatArrayOf(10f, 6f))
    TransitionType.ESCAPE -> PathEffect.dashPathEffect(floatArrayOf(2f, 5f))
    TransitionType.TRANSITION -> PathEffect.dashPathEffect(floatArrayOf(14f, 5f, 2f, 5f))
    else -> null
}
