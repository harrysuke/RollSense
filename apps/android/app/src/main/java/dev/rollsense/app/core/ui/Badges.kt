package dev.rollsense.app.core.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import dev.rollsense.app.core.designsystem.BeltColors
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.Legality
import dev.rollsense.app.core.model.TransitionType

@Composable
fun BeltBadge(belt: Belt, modifier: Modifier = Modifier) {
    if (belt == Belt.UNKNOWN) return
    val label = belt.name.lowercase().replaceFirstChar { it.uppercase() } + " belt"
    Badge(text = label, background = BeltColors.background(belt), foreground = BeltColors.label(belt), modifier = modifier)
}

@Composable
fun LegalityBadge(legality: Legality, modifier: Modifier = Modifier) {
    val background = when (legality) {
        Legality.LEGAL -> MaterialTheme.colorScheme.secondaryContainer
        Legality.RESTRICTED -> MaterialTheme.colorScheme.tertiaryContainer
        Legality.ILLEGAL -> MaterialTheme.colorScheme.errorContainer
        Legality.UNKNOWN -> MaterialTheme.colorScheme.surfaceVariant
    }
    val foreground = when (legality) {
        Legality.LEGAL -> MaterialTheme.colorScheme.onSecondaryContainer
        Legality.RESTRICTED -> MaterialTheme.colorScheme.onTertiaryContainer
        Legality.ILLEGAL -> MaterialTheme.colorScheme.onErrorContainer
        Legality.UNKNOWN -> MaterialTheme.colorScheme.onSurfaceVariant
    }
    Badge(text = legality.name.lowercase(), background = background, foreground = foreground, modifier = modifier)
}

@Composable
fun TypeBadge(type: TransitionType, modifier: Modifier = Modifier) {
    val color = when (type) {
        TransitionType.SUBMISSION -> Color(0xFFE11D48)
        TransitionType.SWEEP -> Color(0xFF059669)
        TransitionType.PASS -> Color(0xFF0284C7)
        TransitionType.ESCAPE -> Color(0xFFD97706)
        TransitionType.TAKEDOWN, TransitionType.THROW -> Color(0xFF7C3AED)
        TransitionType.PIN -> Color(0xFF4F46E5)
        TransitionType.RECOVERY -> Color(0xFFCA8A04)
        TransitionType.TRANSITION -> Color(0xFF0D9488)
        TransitionType.UNKNOWN -> Color(0xFF64748B)
    }
    Badge(
        text = type.name.lowercase().replace('_', ' '),
        background = color.copy(alpha = 0.12f),
        foreground = color,
        modifier = modifier,
    )
}

@Composable
private fun Badge(
    text: String,
    background: Color,
    foreground: Color,
    modifier: Modifier = Modifier,
) {
    Box(
        modifier = modifier
            .clip(RoundedCornerShape(6.dp))
            .background(background)
            .padding(horizontal = 7.dp, vertical = 3.dp),
    ) {
        Text(
            text = text,
            style = MaterialTheme.typography.labelSmall,
            color = foreground,
        )
    }
}
