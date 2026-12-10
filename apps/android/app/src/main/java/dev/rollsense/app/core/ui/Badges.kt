package dev.rollsense.app.core.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.rollsense.app.core.designsystem.BeltColors
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.Legality
import dev.rollsense.app.core.model.TransitionType

/**
 * Belt is data, not decoration: the swatch keeps the belt's own colour in both
 * themes, and only the label changes with the surface behind it.
 */
@Composable
fun BeltSwatch(belt: Belt, modifier: Modifier = Modifier, width: Int = 16) {
    if (belt == Belt.UNKNOWN) return
    Row(
        modifier = modifier
            .size(width = width.dp, height = 5.dp)
            .clip(RoundedCornerShape(2.dp))
            .background(BeltColors.background(belt)),
    ) {}
}

@Composable
fun BeltBadge(belt: Belt, modifier: Modifier = Modifier) {
    if (belt == Belt.UNKNOWN) return
    val label = belt.name.lowercase().replaceFirstChar { it.uppercase() } + " belt"
    Row(
        modifier = modifier,
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        BeltSwatch(belt)
        Text(
            text = label,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.extended.text3,
        )
    }
}

/** Legality as icon + word, so it survives greyscale. */
@Composable
fun LegalityBadge(legality: Legality, modifier: Modifier = Modifier) {
    val color = legality.color()
    Row(
        modifier = modifier,
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        Icon(
            imageVector = legality.icon(),
            contentDescription = null,
            tint = color,
            modifier = Modifier.size(11.dp),
        )
        Text(
            text = legality.label(),
            style = MaterialTheme.typography.labelSmall.copy(
                fontSize = 11.sp,
                letterSpacing = 0.sp,
            ),
            color = color,
        )
    }
}

@Composable
fun TypeBadge(type: TransitionType, modifier: Modifier = Modifier) {
    DotPill(text = type.label(), dotColor = type.strokeColor(), modifier = modifier)
}
