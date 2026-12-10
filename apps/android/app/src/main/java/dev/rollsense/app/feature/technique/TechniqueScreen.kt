package dev.rollsense.app.feature.technique

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.rollsense.app.core.designsystem.ManropeFamily
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.ApiError
import dev.rollsense.app.core.model.LearningState
import dev.rollsense.app.core.model.RiskLevel
import dev.rollsense.app.core.model.Step
import dev.rollsense.app.core.model.Technique
import dev.rollsense.app.core.model.VideoRef
import dev.rollsense.app.core.ui.DotPill
import dev.rollsense.app.core.ui.GhostButton
import dev.rollsense.app.core.ui.IconSquare
import dev.rollsense.app.core.ui.LegalityBadge
import dev.rollsense.app.core.ui.MarkToggle
import dev.rollsense.app.core.ui.Micro
import dev.rollsense.app.core.ui.Pill
import dev.rollsense.app.core.ui.PillTone
import dev.rollsense.app.core.ui.PrimaryButton
import dev.rollsense.app.core.ui.dotColor
import dev.rollsense.app.core.ui.label
import dev.rollsense.app.core.ui.strokeColor

@Composable
fun TechniqueScreen(
    onBack: () -> Unit,
    onOpenTechnique: (String) -> Unit,
    onOpenPosition: (String) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: TechniqueViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val learningState by viewModel.learningState.collectAsStateWithLifecycle()
    val context = LocalContext.current
    val ext = MaterialTheme.extended

    val openVideo: (VideoRef) -> Unit = { video ->
        runCatching {
            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(video.watchUrl())))
        }
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .height(48.dp)
                .padding(horizontal = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            IconSquare(
                icon = Icons.AutoMirrored.Filled.ArrowBack,
                onClick = onBack,
                contentDescription = "Back",
                filled = true,
            )
            Text(
                text = when (val current = state) {
                    is TechniqueUiState.Ready -> current.technique.beltCategory.name
                        .lowercase()
                        .replaceFirstChar { it.uppercase() } + " belt"
                    is TechniqueUiState.Partial -> "Technique"
                    else -> ""
                },
                modifier = Modifier.weight(1f),
                style = MaterialTheme.typography.bodyMedium.copy(
                    fontSize = 12.5.sp,
                    fontWeight = FontWeight.SemiBold,
                ),
                color = ext.text2,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            IconSquare(
                icon = Icons.Filled.Refresh,
                onClick = viewModel::refresh,
                contentDescription = "Refresh",
                filled = true,
            )
        }

        when (val current = state) {
            is TechniqueUiState.Loading -> Box(
                Modifier.fillMaxSize(),
                contentAlignment = Alignment.Center,
            ) {
                CircularProgressIndicator(
                    modifier = Modifier.size(28.dp),
                    strokeWidth = 2.dp,
                    color = ext.brand,
                )
            }

            is TechniqueUiState.Failed -> FailedState(
                error = current.error,
                onRetry = viewModel::refresh,
            )

            is TechniqueUiState.Partial -> TechniqueBody(
                technique = current.technique,
                offline = true,
                partial = true,
                refreshing = current.refreshing,
                onRetry = viewModel::refresh,
                onOpenTechnique = onOpenTechnique,
                onOpenPosition = onOpenPosition,
                onPlay = openVideo,
                learningState = learningState,
                onMark = viewModel::mark,
            )

            is TechniqueUiState.Ready -> TechniqueBody(
                technique = current.technique,
                offline = current.offline,
                partial = false,
                refreshing = current.refreshing,
                onRetry = viewModel::refresh,
                onOpenTechnique = onOpenTechnique,
                onOpenPosition = onOpenPosition,
                onPlay = openVideo,
                learningState = learningState,
                onMark = viewModel::mark,
            )
        }
    }
}

@Composable
private fun FailedState(error: ApiError, onRetry: () -> Unit) {
    val ext = MaterialTheme.extended
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(32.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(
            text = if ((error as? ApiError.Http)?.status == 404) {
                "This technique is no longer in the reviewed catalogue."
            } else {
                error.message
            },
            style = MaterialTheme.typography.titleSmall,
            color = ext.text,
        )
        if (error.retryable) {
            Spacer(Modifier.height(16.dp))
            PrimaryButton(text = "Retry", onClick = onRetry, small = true)
        }
    }
}

@Composable
private fun TechniqueBody(
    technique: Technique,
    offline: Boolean,
    partial: Boolean,
    refreshing: Boolean,
    onRetry: () -> Unit,
    onOpenTechnique: (String) -> Unit,
    onOpenPosition: (String) -> Unit,
    onPlay: (VideoRef) -> Unit,
    learningState: LearningState,
    onMark: (LearningState) -> Unit,
) {
    val ext = MaterialTheme.extended
    val primary = technique.videos.firstOrNull { it.isPrimary } ?: technique.videos.firstOrNull()
    val overview = remember(technique.descriptionMd) { paragraphs(technique.descriptionMd) }

    Column(Modifier.fillMaxSize()) {
        LazyColumn(
            modifier = Modifier.weight(1f),
            contentPadding = PaddingValues(bottom = 20.dp),
        ) {
            item { Hero(technique = technique, primary = primary, onPlay = onPlay) }

            item {
                Column(Modifier.padding(horizontal = 18.dp)) {
                    Spacer(Modifier.height(15.dp))
                    Text(
                        text = technique.name,
                        style = MaterialTheme.typography.headlineSmall,
                        color = ext.text,
                    )

                    val aliasText = technique.aliases
                        .map { it.text }
                        .distinct()
                        .take(4)
                        .joinToString(" · ")
                    if (aliasText.isNotBlank()) {
                        Spacer(Modifier.height(6.dp))
                        Text(
                            text = "Also known as $aliasText",
                            style = MaterialTheme.typography.bodySmall.copy(
                                fontSize = 11.5.sp,
                                lineHeight = 17.sp,
                            ),
                            color = ext.text3,
                        )
                    }

                    Spacer(Modifier.height(12.dp))
                    Row(
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        DotPill(
                            text = technique.difficulty.label(),
                            dotColor = technique.difficulty.dotColor(),
                        )
                        when (technique.riskLevel) {
                            RiskLevel.LOW -> Pill("Low risk", tone = PillTone.OK)
                            RiskLevel.MEDIUM -> Pill("Medium risk", tone = PillTone.WARN)
                            RiskLevel.HIGH -> Pill("High risk", tone = PillTone.SUB)
                            RiskLevel.UNKNOWN -> Unit
                        }
                        if (technique.styles.isNotEmpty()) {
                            Pill(technique.styles.joinToString(" & ") { style ->
                                style.lowercase().replaceFirstChar { it.uppercase() }
                            })
                        }
                    }
                }
            }

            if (partial) {
                item {
                    PartialNotice(onRetry = onRetry, refreshing = refreshing)
                }
            }

            if (technique.ruleSets.isNotEmpty()) {
                item { LegalityCard(technique) }
            }

            if (technique.steps.isNotEmpty()) {
                item {
                    SectionTitle(
                        title = "The route",
                        trailing = "${technique.steps.size} steps · ~${technique.steps.size} min",
                    )
                }
                itemsIndexed(technique.steps) { index, step ->
                    StepRow(
                        step = step,
                        last = index == technique.steps.lastIndex,
                        first = index == 0,
                    )
                }
            }

            if (overview.isNotEmpty()) {
                item { SectionTitle(title = "Overview", trailing = null) }
                item {
                    Column(Modifier.padding(horizontal = 18.dp)) {
                        overview.forEach { paragraph ->
                            Text(
                                text = paragraph,
                                style = MaterialTheme.typography.bodyMedium.copy(
                                    fontSize = 13.sp,
                                    lineHeight = 20.sp,
                                ),
                                color = ext.text2,
                                modifier = Modifier.padding(bottom = 10.dp),
                            )
                        }
                    }
                }
            }

            if (technique.videos.size > 1) {
                item {
                    SectionTitle(
                        title = "More video",
                        trailing = "${technique.videos.size - 1} references",
                    )
                }
                item {
                    Row(
                        Modifier.padding(horizontal = 18.dp),
                        horizontalArrangement = Arrangement.spacedBy(9.dp),
                    ) {
                        technique.videos.drop(1).take(2).forEach { video ->
                            VideoCard(video = video, onClick = { onPlay(video) }, modifier = Modifier.weight(1f))
                        }
                    }
                }
            }

            if (technique.transitions.isNotEmpty()) {
                item {
                    SectionTitle(title = "Leads to", trailing = "${technique.transitions.size}")
                }
                items(technique.transitions.take(4)) { transition ->
                    Row(
                        Modifier
                            .fillMaxWidth()
                            // The transition target is a **position** — the
                            // server's `to` field is a position slug. Sending
                            // it to a technique route 404s for 229 of the 234
                            // techniques (review finding F1).
                            .clickable { onOpenPosition(transition.toSlug) }
                            .padding(horizontal = 18.dp, vertical = 9.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(9.dp),
                    ) {
                        Box(
                            Modifier
                                .size(5.dp)
                                .clip(CircleShape)
                                .background(transition.type.strokeColor()),
                        )
                        Text(
                            text = transition.toName,
                            modifier = Modifier.weight(1f),
                            style = MaterialTheme.typography.bodyMedium.copy(
                                fontSize = 13.sp,
                                fontWeight = FontWeight.SemiBold,
                            ),
                            color = ext.text,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                        Text(
                            text = transition.type.label().uppercase(),
                            style = MaterialTheme.typography.labelSmall.copy(
                                fontSize = 9.5.sp,
                                letterSpacing = 0.57.sp,
                            ),
                            color = ext.text3,
                        )
                    }
                }
            }
        }

        // The mark control sits directly above the action bar, in the thumb
        // zone (principle G7), and is the only thing on this screen that
        // writes anything: a local row, no network round trip.
        Column(
            Modifier
                .fillMaxWidth()
                .background(ext.tabBar)
                .border(1.dp, ext.line)
                .navigationBarsPadding()
                .padding(horizontal = 16.dp, vertical = 11.dp),
        ) {
            MarkToggle(state = learningState, onChange = onMark)
            Spacer(Modifier.height(9.dp))
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(9.dp),
            ) {
                PrimaryButton(
                    text = if (primary != null) "Watch reference" else "No video yet",
                    onClick = { primary?.let(onPlay) },
                    modifier = Modifier.weight(1f),
                )
                GhostButton(
                    text = "",
                    onClick = onRetry,
                    icon = Icons.Filled.Refresh,
                    modifier = Modifier.width(52.dp),
                )
            }
        }
    }
}

@Composable
private fun Hero(
    technique: Technique,
    primary: VideoRef?,
    onPlay: (VideoRef) -> Unit,
) {
    Box(
        Modifier
            .fillMaxWidth()
            .height(206.dp)
            .background(
                Brush.linearGradient(
                    listOf(Color(0xFF3B2E8F), Color(0xFF171D33), Color(0xFF0C111D)),
                ),
            ),
    ) {
        // Faint 45° hatch, as in the design's hero.
        Canvas(Modifier.fillMaxSize()) {
            val step = 13.dp.toPx()
            val stroke = 1.dp.toPx()
            var x = -size.height
            while (x < size.width) {
                drawLine(
                    color = Color.White.copy(alpha = 0.055f),
                    start = Offset(x, 0f),
                    end = Offset(x + size.height, size.height),
                    strokeWidth = stroke,
                )
                x += step
            }
        }

        Box(
            Modifier
                .align(Alignment.Center)
                .size(56.dp)
                .clip(CircleShape)
                .background(Color.White.copy(alpha = 0.14f))
                .border(1.dp, Color.White.copy(alpha = 0.35f), CircleShape)
                .clickable(enabled = primary != null) { primary?.let(onPlay) },
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                Icons.Filled.PlayArrow,
                contentDescription = "Play reference",
                tint = Color.White,
                modifier = Modifier.size(20.dp),
            )
        }

        Row(
            Modifier
                .align(Alignment.TopEnd)
                .padding(14.dp)
                .clip(CircleShape)
                .background(Color(0x99080B12))
                .padding(horizontal = 9.dp, vertical = 5.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(5.dp),
        ) {
            Text(
                text = "REVIEWED",
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 10.sp,
                    letterSpacing = 0.5.sp,
                ),
                color = Color(0xFFC9F7E4),
            )
        }

        Row(
            Modifier
                .align(Alignment.BottomStart)
                .padding(16.dp),
            horizontalArrangement = Arrangement.spacedBy(7.dp),
        ) {
            primary?.durationSeconds?.let { HeroChip(formatDuration(it)) }
            HeroChip(
                primary?.channelName?.takeIf { it.isNotBlank() } ?: "YouTube",
            )
        }
    }
}

@Composable
private fun HeroChip(text: String) {
    Box(
        Modifier
            .clip(CircleShape)
            .background(Color(0x9E080B12))
            .padding(horizontal = 9.dp, vertical = 4.dp),
    ) {
        Text(
            text = text,
            style = MaterialTheme.typography.labelSmall.copy(
                fontSize = 10.5.sp,
                letterSpacing = 0.2.sp,
            ),
            color = Color(0xFFE9EEF8),
        )
    }
}

@Composable
private fun LegalityCard(technique: Technique) {
    val ext = MaterialTheme.extended
    val rows = technique.ruleSets.take(3)
    Column(
        Modifier
            .padding(horizontal = 18.dp)
            .padding(top = 16.dp)
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(MaterialTheme.colorScheme.surface)
            .border(1.dp, ext.line, RoundedCornerShape(16.dp)),
    ) {
        Box(Modifier.padding(start = 13.dp, top = 11.dp)) {
            Micro("Legality")
        }
        Row(
            Modifier
                .fillMaxWidth()
                .padding(start = 5.dp, end = 5.dp, top = 9.dp, bottom = 11.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            rows.forEachIndexed { index, rule ->
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .padding(horizontal = 9.dp)
                        .drawBehind {
                            if (index > 0) {
                                drawLine(
                                    color = ext.line,
                                    start = Offset(0f, 0f),
                                    end = Offset(0f, size.height),
                                    strokeWidth = 1.dp.toPx(),
                                )
                            }
                        },
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text(
                        text = rule.code.uppercase(),
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontSize = 10.sp,
                            letterSpacing = 0.6.sp,
                        ),
                        color = ext.text3,
                    )
                    Spacer(Modifier.height(5.dp))
                    LegalityBadge(rule.legality)
                }
            }
        }
    }
}

@Composable
private fun SectionTitle(title: String, trailing: String?) {
    val ext = MaterialTheme.extended
    Row(
        Modifier
            .fillMaxWidth()
            .padding(start = 18.dp, end = 18.dp, top = 22.dp, bottom = 8.dp),
        verticalAlignment = Alignment.Bottom,
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Text(text = title, style = MaterialTheme.typography.titleSmall, color = ext.text)
        if (trailing != null) {
            Text(
                text = trailing,
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 10.5.sp,
                    letterSpacing = 0.sp,
                ),
                color = ext.text3,
            )
        }
    }
}

@Composable
private fun StepRow(step: Step, last: Boolean, first: Boolean) {
    val ext = MaterialTheme.extended
    Row(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 18.dp)
            .drawBehind {
                if (!last) {
                    val x = 11.5.dp.toPx()
                    drawLine(
                        color = ext.line2,
                        start = Offset(x, 34.dp.toPx()),
                        end = Offset(x, size.height),
                        strokeWidth = 1.5.dp.toPx(),
                    )
                }
            }
            .padding(top = 12.dp, bottom = 14.dp),
    ) {
        Box(
            Modifier
                .size(23.dp)
                .clip(CircleShape)
                .background(if (first) ext.brandSolid else ext.surface2)
                .border(
                    1.dp,
                    if (first) Color.Transparent else ext.line2,
                    CircleShape,
                ),
            contentAlignment = Alignment.Center,
        ) {
            Text(
                text = step.ordinal.toString(),
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 10.5.sp,
                    letterSpacing = 0.sp,
                    fontWeight = FontWeight.Bold,
                ),
                color = if (first) Color.White else ext.text2,
            )
        }
        Spacer(Modifier.width(12.dp))
        Text(
            text = stripMarkdown(step.textMd),
            style = MaterialTheme.typography.bodyMedium.copy(
                fontSize = 13.sp,
                lineHeight = 20.sp,
            ),
            color = if (first) ext.text else ext.text2,
        )
    }
}

@Composable
private fun PartialNotice(onRetry: () -> Unit, refreshing: Boolean) {
    val ext = MaterialTheme.extended
    Row(
        Modifier
            .padding(horizontal = 18.dp)
            .padding(top = 14.dp)
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(ext.amber.copy(alpha = 0.10f))
            .padding(12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Text(
            text = "Only the catalogue row is cached. Steps and videos need one connection.",
            modifier = Modifier.weight(1f),
            style = MaterialTheme.typography.bodySmall.copy(fontSize = 11.5.sp),
            color = ext.amber,
        )
        if (refreshing) {
            CircularProgressIndicator(
                modifier = Modifier.size(16.dp),
                strokeWidth = 2.dp,
                color = ext.amber,
            )
        } else {
            Text(
                text = "Fetch",
                modifier = Modifier.clickable(onClick = onRetry),
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 11.sp,
                    letterSpacing = 0.sp,
                    fontWeight = FontWeight.Bold,
                ),
                color = ext.amber,
            )
        }
    }
}

@Composable
private fun VideoCard(video: VideoRef, onClick: () -> Unit, modifier: Modifier = Modifier) {
    val ext = MaterialTheme.extended
    Column(
        modifier = modifier
            .clip(RoundedCornerShape(12.dp))
            .background(ext.surface2)
            .border(1.dp, ext.line, RoundedCornerShape(12.dp))
            .clickable(onClick = onClick),
    ) {
        Box(
            Modifier
                .fillMaxWidth()
                .height(62.dp)
                .background(
                    Brush.linearGradient(listOf(Color(0xFF2B2456), Color(0xFF101426))),
                ),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                Icons.Filled.PlayArrow,
                contentDescription = null,
                tint = Color.White.copy(alpha = 0.75f),
                modifier = Modifier.size(18.dp),
            )
        }
        Column(Modifier.padding(horizontal = 9.dp, vertical = 8.dp)) {
            Text(
                text = video.title.ifBlank { "Reference" },
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 10.5.sp,
                    lineHeight = 14.sp,
                    letterSpacing = 0.sp,
                    fontWeight = FontWeight.SemiBold,
                ),
                color = ext.text,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(Modifier.height(3.dp))
            Text(
                text = listOfNotNull(
                    video.durationSeconds?.let(::formatDuration),
                    video.channelName.takeIf { it.isNotBlank() } ?: "YouTube",
                ).joinToString(" · "),
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 9.5.sp,
                    letterSpacing = 0.sp,
                    fontWeight = FontWeight.Normal,
                ),
                color = ext.text3,
                maxLines = 1,
            )
        }
    }
}

private fun formatDuration(seconds: Int): String {
    val minutes = seconds / 60
    val rest = seconds % 60
    return "$minutes:${rest.toString().padStart(2, '0')}"
}

/** Splits the markdown body into paragraphs and drops heading markers. */
private fun paragraphs(markdown: String): List<String> =
    markdown
        .split(Regex("\\n\\s*\\n"))
        .map { stripMarkdown(it) }
        .filter { it.isNotBlank() }

private fun stripMarkdown(text: String): String =
    text
        .replace(Regex("^#{1,6}\\s*", RegexOption.MULTILINE), "")
        .replace("**", "")
        .replace("__", "")
        .replace(Regex("^[-*]\\s+", RegexOption.MULTILINE), "")
        .trim()
