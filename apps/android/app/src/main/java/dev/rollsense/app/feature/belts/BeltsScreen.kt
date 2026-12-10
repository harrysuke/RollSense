package dev.rollsense.app.feature.belts

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.Info
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.rollsense.app.core.designsystem.BeltColors
import dev.rollsense.app.core.designsystem.ManropeFamily
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.ProgressSnapshot
import dev.rollsense.app.core.model.TechniqueStub
import dev.rollsense.app.core.ui.AppBar
import dev.rollsense.app.core.ui.BarIcon
import dev.rollsense.app.core.ui.BeltProgressBar
import dev.rollsense.app.core.ui.Micro
import dev.rollsense.app.core.ui.ProgressBar
import dev.rollsense.app.core.ui.SectionHead
import dev.rollsense.app.core.ui.SurfaceCard
import dev.rollsense.app.core.ui.dotColor
import dev.rollsense.app.core.ui.label

private data class BeltStage(val belt: Belt, val blurb: String)

private val stages = listOf(
    BeltStage(Belt.WHITE, "Foundations · 0–6 months"),
    BeltStage(Belt.BLUE, "Escapes and chains · 1–2 years"),
    BeltStage(Belt.PURPLE, "Systems · 3–5 years"),
    BeltStage(Belt.BROWN, "Refinement"),
    BeltStage(Belt.BLACK, "Teaching and depth"),
)

@Composable
fun BeltsScreen(
    onOpenTechnique: (String) -> Unit,
    viewModel: BeltsViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val ext = MaterialTheme.extended

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        AppBar(title = "Belts") {
            BarIcon(Icons.Filled.Info, {}, "About belts")
        }

        LazyColumn(
            contentPadding = PaddingValues(start = 18.dp, end = 18.dp, bottom = 24.dp),
        ) {
            item {
                Text(
                    text = "What should I learn next? Each belt lists the reviewed techniques a coach " +
                        "would expect you to know.",
                    style = MaterialTheme.typography.bodyMedium.copy(fontSize = 13.5.sp),
                    color = ext.text2,
                )
                Spacer(Modifier.height(16.dp))
            }

            item { CoverageCard(state) }

            item {
                Column(Modifier.padding(top = 20.dp)) {
                    stages.forEach { stage ->
                        BeltRow(stage = stage, progress = state.progress)
                    }
                }
            }

            item {
                SectionHead(
                    title = "Not yet cached",
                    action = if (state.uncached.isEmpty()) "All cached" else "${state.cached}/${state.total}",
                )
            }

            if (state.uncached.isEmpty()) {
                item {
                    Text(
                        text = "Every record opens without a signal.",
                        style = MaterialTheme.typography.bodySmall,
                        color = ext.text3,
                    )
                }
            }

            items(state.uncached.size) { index ->
                val stub = state.uncached[index]
                UncachedRow(stub = stub, onClick = { onOpenTechnique(stub.slug) })
            }
        }
    }
}

@Composable
private fun CoverageCard(state: BeltsUiState) {
    val ext = MaterialTheme.extended
    val progress = state.progress
    val syllabus = progress.techniqueTotal

    SurfaceCard(modifier = Modifier.fillMaxWidth(), radius = 18.dp) {
        Column(Modifier.padding(16.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Column {
                    Micro("Your progress")
                    Spacer(Modifier.height(4.dp))
                    Text(
                        text = if (syllabus > 0) {
                            "${progress.learnedCount} of $syllabus learned"
                        } else {
                            "Nothing marked yet"
                        },
                        style = MaterialTheme.typography.titleSmall.copy(fontSize = 15.sp),
                        color = ext.text,
                    )
                }
                Text(
                    text = "Level ${progress.level}",
                    style = MaterialTheme.typography.titleLarge.copy(
                        fontFamily = ManropeFamily,
                        fontWeight = FontWeight.ExtraBold,
                        fontSize = 22.sp,
                    ),
                    color = ext.brand,
                )
            }
            Spacer(Modifier.height(12.dp))
            BeltProgressBar(
                learnedFraction = progress.catalogueFraction,
                learningFraction = overallLearningFraction(progress),
            )
            Spacer(Modifier.height(9.dp))
            Text(
                text = "${state.cached} of ${state.total} cached in full",
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 10.5.sp,
                    letterSpacing = 0.sp,
                ),
                color = ext.text3,
            )
        }
    }
}

/**
 * The share of the syllabus that is on the learner's list, learned or not.
 *
 * It is computed against the syllabus total rather than by summing the belt
 * fractions, so a belt the learner has not touched cannot dilute the number.
 */
private fun overallLearningFraction(progress: ProgressSnapshot): Float {
    val total = progress.techniqueTotal
    if (total <= 0) return 0f
    return (progress.learningCount.toFloat() / total).coerceIn(0f, 1f)
}

@Composable
private fun BeltRow(stage: BeltStage, progress: ProgressSnapshot) {
    val ext = MaterialTheme.extended
    // The denominator is the server's syllabus count for this belt, not the
    // number of rows this device happens to hold (principle G2).
    val total = progress.totalsByBelt[stage.belt] ?: 0
    val learned = progress.learnedByBelt[stage.belt] ?: 0
    val learning = progress.learningByBelt[stage.belt] ?: 0
    val present = total > 0

    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 9.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        BeltSwatchWithKnot(belt = stage.belt, dimmed = !present)
        Column(Modifier.weight(1f)) {
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(
                    text = stage.belt.name.lowercase().replaceFirstChar { it.uppercase() },
                    style = MaterialTheme.typography.titleSmall.copy(
                        fontSize = 13.5.sp,
                        fontWeight = FontWeight.SemiBold,
                    ),
                    color = if (present) ext.text else ext.text3,
                )
                Text(
                    text = if (present) "$learned / $total" else "—",
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 11.sp,
                        letterSpacing = 0.sp,
                        fontWeight = FontWeight.SemiBold,
                    ),
                    color = if (learned > 0) ext.text2 else ext.text3,
                )
            }
            Text(
                text = stage.blurb,
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 10.5.sp,
                    letterSpacing = 0.sp,
                    fontWeight = FontWeight.Normal,
                ),
                color = ext.text3,
            )
            Spacer(Modifier.height(7.dp))
            BeltProgressBar(
                learnedFraction = progress.beltFraction(stage.belt),
                learningFraction = progress.beltLearningFraction(stage.belt),
            )
            if (learning > 0) {
                Spacer(Modifier.height(5.dp))
                Text(
                    text = "$learning on your list",
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.sp,
                        letterSpacing = 0.sp,
                        fontWeight = FontWeight.Normal,
                    ),
                    color = ext.emerald.copy(alpha = 0.85f),
                )
            }
        }
    }
}

/** A belt with its knot: a darker band near the trailing end, as in the design. */
@Composable
private fun BeltSwatchWithKnot(belt: Belt, dimmed: Boolean) {
    val color = BeltColors.background(belt)
    Box(
        Modifier
            .width(40.dp)
            .height(12.dp)
            .clip(RoundedCornerShape(3.dp))
            .background(if (dimmed) color.copy(alpha = 0.45f) else color)
            .border(
                1.dp,
                androidx.compose.ui.graphics.Color.White.copy(alpha = 0.22f),
                RoundedCornerShape(3.dp),
            ),
    ) {
        Box(
            Modifier
                .align(Alignment.CenterEnd)
                .padding(end = 7.dp)
                .width(6.dp)
                .fillMaxHeight()
                .background(androidx.compose.ui.graphics.Color.Black.copy(alpha = 0.28f)),
        )
    }
}

@Composable
private fun UncachedRow(stub: TechniqueStub, onClick: () -> Unit) {
    val ext = MaterialTheme.extended
    Row(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .clickable(onClick = onClick)
            .padding(vertical = 11.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(11.dp),
    ) {
        Box(
            Modifier
                .size(5.dp)
                .clip(RoundedCornerShape(2.dp))
                .background(stub.difficulty.dotColor()),
        )
        Column(Modifier.weight(1f)) {
            Text(
                text = stub.name,
                style = MaterialTheme.typography.titleSmall.copy(
                    fontSize = 13.5.sp,
                    fontWeight = FontWeight.SemiBold,
                ),
                color = ext.text,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(Modifier.height(3.dp))
            Text(
                text = "${stub.difficulty.label()} · opens with a connection",
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 11.sp,
                    letterSpacing = 0.sp,
                    fontWeight = FontWeight.Normal,
                ),
                color = ext.text3,
                maxLines = 1,
            )
        }
        Icon(
            Icons.Filled.ChevronRight,
            contentDescription = null,
            tint = ext.text3,
            modifier = Modifier.size(16.dp),
        )
    }
}
