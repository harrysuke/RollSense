package dev.rollsense.app.core.ui

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.CallSplit
import androidx.compose.material.icons.automirrored.filled.HelpOutline
import androidx.compose.material.icons.filled.AccountTree
import androidx.compose.material.icons.filled.ArrowDownward
import androidx.compose.material.icons.filled.ArrowUpward
import androidx.compose.material.icons.filled.Block
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Layers
import androidx.compose.material.icons.filled.PushPin
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Shield
import androidx.compose.material.icons.filled.SwapHoriz
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import dev.rollsense.app.core.designsystem.TypeEscape
import dev.rollsense.app.core.designsystem.TypePass
import dev.rollsense.app.core.designsystem.TypePin
import dev.rollsense.app.core.designsystem.TypeRecovery
import dev.rollsense.app.core.designsystem.TypeSubmission
import dev.rollsense.app.core.designsystem.TypeSweep
import dev.rollsense.app.core.designsystem.TypeTakedown
import dev.rollsense.app.core.designsystem.TypeThrow
import dev.rollsense.app.core.designsystem.TypeTransition
import dev.rollsense.app.core.designsystem.TypeUnknown
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.Difficulty
import dev.rollsense.app.core.model.Legality
import dev.rollsense.app.core.model.TransitionType

/**
 * One place where a domain enum becomes a colour and a glyph.
 *
 * The graph legend, the list rows and the technique header all read from here,
 * so "submission is rose" cannot drift between the map and the list.
 */

fun TransitionType.strokeColor(): Color = when (this) {
    TransitionType.SUBMISSION -> TypeSubmission
    TransitionType.SWEEP -> TypeSweep
    TransitionType.PASS -> TypePass
    TransitionType.ESCAPE -> TypeEscape
    TransitionType.TAKEDOWN -> TypeTakedown
    TransitionType.THROW -> TypeThrow
    TransitionType.PIN -> TypePin
    TransitionType.RECOVERY -> TypeRecovery
    TransitionType.TRANSITION -> TypeTransition
    TransitionType.UNKNOWN -> TypeUnknown
}

fun TransitionType.icon(): ImageVector = when (this) {
    TransitionType.SUBMISSION -> Icons.Filled.Layers
    TransitionType.SWEEP -> Icons.Filled.SwapHoriz
    TransitionType.PASS -> Icons.AutoMirrored.Filled.CallSplit
    TransitionType.ESCAPE -> Icons.Filled.ArrowUpward
    TransitionType.TAKEDOWN -> Icons.Filled.ArrowDownward
    TransitionType.THROW -> Icons.Filled.ArrowUpward
    TransitionType.PIN -> Icons.Filled.PushPin
    TransitionType.RECOVERY -> Icons.Filled.Refresh
    TransitionType.TRANSITION -> Icons.Filled.AccountTree
    TransitionType.UNKNOWN -> Icons.AutoMirrored.Filled.HelpOutline
}

fun TransitionType.label(): String = when (this) {
    TransitionType.SUBMISSION -> "Submission"
    TransitionType.SWEEP -> "Sweep"
    TransitionType.PASS -> "Pass"
    TransitionType.ESCAPE -> "Escape"
    TransitionType.TAKEDOWN -> "Takedown"
    TransitionType.THROW -> "Throw"
    TransitionType.PIN -> "Pin"
    TransitionType.RECOVERY -> "Recovery"
    TransitionType.TRANSITION -> "Transition"
    TransitionType.UNKNOWN -> "Other"
}

fun Difficulty.label(): String = when (this) {
    Difficulty.BEGINNER -> "Beginner"
    Difficulty.INTERMEDIATE -> "Intermediate"
    Difficulty.ADVANCED -> "Advanced"
    Difficulty.UNKNOWN -> "Unrated"
}

@Composable
fun Difficulty.dotColor(): Color {
    val ext = MaterialTheme.extended
    return when (this) {
        Difficulty.BEGINNER -> ext.emerald
        Difficulty.INTERMEDIATE -> ext.amber
        Difficulty.ADVANCED -> ext.rose
        Difficulty.UNKNOWN -> ext.text3
    }
}

fun Legality.label(): String = when (this) {
    Legality.LEGAL -> "Legal"
    Legality.RESTRICTED -> "Restricted"
    Legality.ILLEGAL -> "Illegal"
    Legality.UNKNOWN -> "Unrated"
}

@Composable
fun Legality.color(): Color {
    val ext = MaterialTheme.extended
    return when (this) {
        Legality.LEGAL -> ext.emerald
        Legality.RESTRICTED -> ext.amber
        Legality.ILLEGAL -> ext.rose
        Legality.UNKNOWN -> ext.text3
    }
}

fun Legality.icon(): ImageVector = when (this) {
    Legality.LEGAL -> Icons.Filled.Check
    Legality.RESTRICTED -> Icons.Filled.Shield
    Legality.ILLEGAL -> Icons.Filled.Block
    Legality.UNKNOWN -> Icons.AutoMirrored.Filled.HelpOutline
}
