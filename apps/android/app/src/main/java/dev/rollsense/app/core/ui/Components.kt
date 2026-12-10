package dev.rollsense.app.core.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Check
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.LearningState

/**
 * The design file's primitives, transcribed once.
 *
 * Radii, heights and type sizes here are read from `docs/design/mobile-ui.html`
 * (`.pill`, `.btn`, `.seg`, `.chip`, `.card`, `.bar`, `.micro`). Screens compose
 * these instead of re-deriving values, which is the only way seven screens stay
 * on the same grid.
 */

// --- labels ------------------------------------------------------------------

/** `.micro` — uppercase eyebrow text. */
@Composable
fun Micro(
    text: String,
    modifier: Modifier = Modifier,
    color: Color = MaterialTheme.extended.text3,
) {
    Text(
        text = text.uppercase(),
        modifier = modifier,
        style = MaterialTheme.typography.labelMedium,
        color = color,
    )
}

// --- pill --------------------------------------------------------------------

enum class PillTone { NEUTRAL, BRAND, OK, WARN, SUB }

@Composable
fun Pill(
    text: String,
    modifier: Modifier = Modifier,
    tone: PillTone = PillTone.NEUTRAL,
    height: Dp = 22.dp,
    fontSize: TextUnit = 10.5.sp,
) {
    val ext = MaterialTheme.extended
    val background = when (tone) {
        PillTone.NEUTRAL -> ext.surface2
        PillTone.BRAND -> ext.brandSoft
        PillTone.OK -> ext.emerald.copy(alpha = 0.14f)
        PillTone.WARN -> ext.amber.copy(alpha = 0.14f)
        PillTone.SUB -> ext.rose.copy(alpha = 0.14f)
    }
    val foreground = when (tone) {
        PillTone.NEUTRAL -> ext.text2
        PillTone.BRAND -> ext.brand
        PillTone.OK -> ext.emerald
        PillTone.WARN -> ext.amber
        PillTone.SUB -> ext.rose
    }
    Row(
        modifier = modifier
            .height(height)
            .clip(CircleShape)
            .background(background)
            .then(
                if (tone == PillTone.NEUTRAL) {
                    Modifier.border(1.dp, ext.line, CircleShape)
                } else {
                    Modifier
                },
            )
            .padding(horizontal = 9.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(5.dp),
    ) {
        Text(
            text = text,
            style = MaterialTheme.typography.labelSmall.copy(
                fontSize = fontSize,
                letterSpacing = 0.4.sp,
            ),
            color = foreground,
            maxLines = 1,
        )
    }
}

/** A pill with a leading colour dot — difficulty, legality, transition type. */
@Composable
fun DotPill(
    text: String,
    dotColor: Color,
    modifier: Modifier = Modifier,
    tone: PillTone = PillTone.NEUTRAL,
    fontSize: TextUnit = 10.5.sp,
) {
    val ext = MaterialTheme.extended
    val background = if (tone == PillTone.NEUTRAL) ext.surface2 else Color.Transparent
    Row(
        modifier = modifier
            .height(22.dp)
            .clip(CircleShape)
            .background(background)
            .then(
                if (tone == PillTone.NEUTRAL) {
                    Modifier.border(1.dp, ext.line, CircleShape)
                } else {
                    Modifier
                },
            )
            .padding(horizontal = 9.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(5.dp),
    ) {
        Box(
            Modifier
                .size(5.dp)
                .clip(CircleShape)
                .background(dotColor),
        )
        Text(
            text = text,
            style = MaterialTheme.typography.labelSmall.copy(
                fontSize = fontSize,
                letterSpacing = 0.4.sp,
            ),
            color = ext.text2,
            maxLines = 1,
        )
    }
}

// --- buttons -----------------------------------------------------------------

@Composable
fun PrimaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    small: Boolean = false,
    icon: ImageVector? = null,
) {
    val ext = MaterialTheme.extended
    Row(
        modifier = modifier
            .height(if (small) 38.dp else 46.dp)
            .clip(RoundedCornerShape(if (small) 11.dp else 14.dp))
            .background(ext.brandSolid)
            .clickable(onClick = onClick)
            .padding(horizontal = 18.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.Center,
    ) {
        if (icon != null) {
            Icon(icon, contentDescription = null, tint = ext.onBrandSolid, modifier = Modifier.size(17.dp))
            Spacer(Modifier.width(8.dp))
        }
        Text(
            text = text,
            style = MaterialTheme.typography.labelLarge.copy(
                fontSize = if (small) 13.sp else 14.sp,
                fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold,
            ),
            color = ext.onBrandSolid,
            maxLines = 1,
        )
    }
}

@Composable
fun GhostButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    small: Boolean = false,
    icon: ImageVector? = null,
) {
    val ext = MaterialTheme.extended
    Row(
        modifier = modifier
            .height(if (small) 38.dp else 46.dp)
            .clip(RoundedCornerShape(if (small) 11.dp else 14.dp))
            .background(ext.surface2)
            .border(1.dp, ext.line, RoundedCornerShape(if (small) 11.dp else 14.dp))
            .clickable(onClick = onClick)
            .padding(horizontal = 18.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.Center,
    ) {
        if (icon != null) {
            Icon(icon, contentDescription = null, tint = ext.text, modifier = Modifier.size(17.dp))
            Spacer(Modifier.width(8.dp))
        }
        Text(
            text = text,
            style = MaterialTheme.typography.labelLarge.copy(
                fontSize = if (small) 13.sp else 14.sp,
                fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold,
            ),
            color = ext.text,
            maxLines = 1,
        )
    }
}

/** Square icon-only button, 34dp, as in the app bars. */
@Composable
fun IconSquare(
    icon: ImageVector,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    contentDescription: String? = null,
    filled: Boolean = false,
) {
    val ext = MaterialTheme.extended
    Box(
        modifier = modifier
            .size(34.dp)
            .clip(RoundedCornerShape(10.dp))
            .then(if (filled) Modifier.background(ext.surface2).border(1.dp, ext.line, RoundedCornerShape(10.dp)) else Modifier)
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Icon(icon, contentDescription = contentDescription, tint = ext.text2, modifier = Modifier.size(19.dp))
    }
}

// --- segmented control -------------------------------------------------------

@Composable
fun <T> Segmented(
    options: List<Pair<T, String>>,
    selected: T,
    onSelect: (T) -> Unit,
    modifier: Modifier = Modifier,
) {
    val ext = MaterialTheme.extended
    Row(
        modifier = modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(13.dp))
            .background(ext.surface2)
            .border(1.dp, ext.line, RoundedCornerShape(13.dp))
            .padding(3.dp),
        horizontalArrangement = Arrangement.spacedBy(3.dp),
    ) {
        options.forEach { (value, label) ->
            val on = value == selected
            Box(
                modifier = Modifier
                    .weight(1f)
                    .height(34.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .then(if (on) Modifier.background(ext.surface3) else Modifier)
                    .clickable { onSelect(value) },
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = label,
                    style = MaterialTheme.typography.labelLarge.copy(
                        fontSize = 12.5.sp,
                        fontWeight = if (on) {
                            androidx.compose.ui.text.font.FontWeight.Bold
                        } else {
                            androidx.compose.ui.text.font.FontWeight.SemiBold
                        },
                    ),
                    color = if (on) ext.text else ext.text2,
                    maxLines = 1,
                )
            }
        }
    }
}

// --- chip --------------------------------------------------------------------

@Composable
fun FilterChip(
    label: String,
    selected: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val ext = MaterialTheme.extended
    Box(
        modifier = modifier
            .height(32.dp)
            .clip(CircleShape)
            .then(
                if (selected) {
                    Modifier.background(ext.text)
                } else {
                    Modifier.background(Color.Transparent).border(1.dp, ext.line, CircleShape)
                },
            )
            .clickable(onClick = onClick)
            .padding(horizontal = 13.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = label,
            style = MaterialTheme.typography.labelLarge.copy(fontSize = 12.5.sp),
            color = if (selected) MaterialTheme.colorScheme.background else ext.text2,
            maxLines = 1,
        )
    }
}

// --- structure ---------------------------------------------------------------

@Composable
fun SectionHead(
    title: String,
    modifier: Modifier = Modifier,
    action: String? = null,
    onAction: (() -> Unit)? = null,
) {
    val ext = MaterialTheme.extended
    Row(
        modifier = modifier
            .fillMaxWidth()
            .padding(top = 22.dp, bottom = 11.dp),
        verticalAlignment = Alignment.Bottom,
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Text(text = title, style = MaterialTheme.typography.titleSmall, color = ext.text)
        if (action != null) {
            Text(
                text = action,
                style = MaterialTheme.typography.labelLarge.copy(fontSize = 11.5.sp),
                color = ext.brand,
                modifier = Modifier.clickable(enabled = onAction != null) { onAction?.invoke() },
            )
        }
    }
}

@Composable
fun Hairline(modifier: Modifier = Modifier) {
    Box(
        modifier
            .fillMaxWidth()
            .height(1.dp)
            .background(MaterialTheme.extended.line),
    )
}

/** `.bar` — 6dp track, brand gradient fill. */
@Composable
fun ProgressBar(fraction: Float, modifier: Modifier = Modifier) {
    val ext = MaterialTheme.extended
    Box(
        modifier
            .fillMaxWidth()
            .height(6.dp)
            .clip(CircleShape)
            .background(ext.surface3),
    ) {
        Box(
            Modifier
                .fillMaxWidth(fraction.coerceIn(0f, 1f))
                .height(6.dp)
                .clip(CircleShape)
                .background(
                    Brush.horizontalGradient(
                        listOf(ext.brandSolid, ext.brand),
                    ),
                ),
        )
    }
}

@Composable
fun SurfaceCard(
    modifier: Modifier = Modifier,
    radius: Dp = 20.dp,
    content: @Composable ColumnScope.() -> Unit,
) {
    val ext = MaterialTheme.extended
    Column(
        modifier = modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(radius))
            .background(MaterialTheme.colorScheme.surface)
            .border(1.dp, ext.line, RoundedCornerShape(radius)),
        content = content,
    )
}

/** 34dp rounded square holding a tinted glyph — `.tech-sq` / `.res-ic`. */
@Composable
fun IconTile(
    icon: ImageVector,
    tint: Color,
    modifier: Modifier = Modifier,
    container: Color = tint.copy(alpha = 0.13f),
    size: Dp = 34.dp,
    iconSize: Dp = 16.dp,
    radius: Dp = 10.dp,
) {
    Box(
        modifier = modifier
            .size(size)
            .clip(RoundedCornerShape(radius))
            .background(container),
        contentAlignment = Alignment.Center,
    ) {
        Icon(icon, contentDescription = null, tint = tint, modifier = Modifier.size(iconSize))
    }
}

/** Single-line ellipsised body text, used everywhere a row can overflow. */
@Composable
fun OneLine(
    text: String,
    style: TextStyle,
    color: Color,
    modifier: Modifier = Modifier,
    maxLines: Int = 1,
) {
    Text(
        text = text,
        modifier = modifier,
        style = style,
        color = color,
        maxLines = maxLines,
        overflow = TextOverflow.Ellipsis,
    )
}

/** Fixed-height spacer, so `Spacer(Modifier.height(x))` stops being noise. */
@Composable
fun VSpace(height: Dp) {
    Spacer(Modifier.heightIn(min = height).height(height))
}

// --- progress ----------------------------------------------------------------

/**
 * A belt bar with two segments: the techniques on the learner's list, then the
 * techniques marked learned.
 *
 * Two segments rather than one because the two states are different claims.
 * "On my list" means *I intend to learn this*; "learned" means *I can do this*.
 * Collapsing them into a single bar would hide which one the learner meant.
 *
 * The learned segment is drawn last so it sits on top of the list segment: the
 * two are cumulative, and the eye should land on the stronger claim.
 */
@Composable
fun BeltProgressBar(
    learnedFraction: Float,
    learningFraction: Float,
    modifier: Modifier = Modifier,
) {
    val ext = MaterialTheme.extended
    val learned = learnedFraction.coerceIn(0f, 1f)
    val learning = learningFraction.coerceIn(0f, 1f)
    Box(
        modifier
            .fillMaxWidth()
            .height(6.dp)
            .clip(CircleShape)
            .background(ext.surface3),
    ) {
        if (learning > 0f) {
            Box(
                Modifier
                    .fillMaxWidth(learning)
                    .height(6.dp)
                    .clip(CircleShape)
                    .background(ext.emerald.copy(alpha = 0.55f)),
            )
        }
        if (learned > 0f) {
            Box(
                Modifier
                    .fillMaxWidth(learned)
                    .height(6.dp)
                    .clip(CircleShape)
                    .background(
                        Brush.horizontalGradient(listOf(ext.brandSolid, ext.brand)),
                    ),
            )
        }
    }
}

/**
 * The mark control: two toggles that a second tap clears.
 *
 * Three states cannot live in a single toggle, so the control is a pair —
 * "On my list" and "Learned" — and tapping the active one returns the
 * technique to unmarked. Two taps maximum, and fully reversible (principle
 * G6).
 *
 * 48 dp tall, because this is the app's only irreversible-looking action and
 * it lives at the bottom of the screen where a thumb reaches (principle G7).
 */
@Composable
fun MarkToggle(
    state: LearningState,
    onChange: (LearningState) -> Unit,
    modifier: Modifier = Modifier,
) {
    val ext = MaterialTheme.extended
    Row(
        modifier = modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        MarkToggleButton(
            label = "On my list",
            selected = state == LearningState.LEARNING,
            accent = ext.emerald,
            onClick = {
                onChange(if (state == LearningState.LEARNING) LearningState.NEW else LearningState.LEARNING)
            },
            modifier = Modifier.weight(1f),
        )
        MarkToggleButton(
            label = "Learned",
            selected = state == LearningState.LEARNED,
            accent = ext.brand,
            onClick = {
                onChange(if (state == LearningState.LEARNED) LearningState.NEW else LearningState.LEARNED)
            },
            modifier = Modifier.weight(1f),
        )
    }
}

@Composable
private fun MarkToggleButton(
    label: String,
    selected: Boolean,
    accent: Color,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val ext = MaterialTheme.extended
    Row(
        modifier = modifier
            .height(48.dp)
            .clip(RoundedCornerShape(13.dp))
            .background(if (selected) accent.copy(alpha = 0.15f) else ext.surface2)
            .border(
                1.dp,
                if (selected) accent.copy(alpha = 0.55f) else ext.line,
                RoundedCornerShape(13.dp),
            )
            .clickable(onClick = onClick)
            .padding(horizontal = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.Center,
    ) {
        Icon(
            imageVector = if (selected) Icons.Filled.Check else Icons.Filled.Add,
            contentDescription = null,
            tint = if (selected) accent else ext.text3,
            modifier = Modifier.size(16.dp),
        )
        Spacer(Modifier.width(7.dp))
        Text(
            text = label,
            style = MaterialTheme.typography.labelLarge.copy(
                fontSize = 13.sp,
                fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold,
            ),
            color = if (selected) accent else ext.text2,
            maxLines = 1,
        )
    }
}
