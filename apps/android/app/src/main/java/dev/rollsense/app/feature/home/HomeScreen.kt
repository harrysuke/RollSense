package dev.rollsense.app.feature.home

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Map
import androidx.compose.material.icons.filled.DarkMode
import androidx.compose.material.icons.filled.Schedule
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.WbSunny
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.rollsense.app.core.designsystem.LocalThemeController
import dev.rollsense.app.core.designsystem.MatText
import dev.rollsense.app.core.designsystem.MatText3
import dev.rollsense.app.core.designsystem.ThemeMode
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.Position
import dev.rollsense.app.core.ui.AppBar
import dev.rollsense.app.core.ui.BarIcon
import dev.rollsense.app.core.ui.GhostButton
import dev.rollsense.app.core.ui.Micro
import dev.rollsense.app.core.ui.Pill
import dev.rollsense.app.core.ui.PillTone
import dev.rollsense.app.core.ui.PrimaryButton
import dev.rollsense.app.core.ui.ProgressBar
import dev.rollsense.app.core.ui.SectionHead
import dev.rollsense.app.core.ui.SurfaceCard
import java.time.LocalDate
import java.time.LocalTime
import java.time.format.DateTimeFormatter
import java.util.Locale

@Composable
fun HomeScreen(
    onOpenSearch: () -> Unit,
    onOpenTechnique: (String) -> Unit,
    onOpenExplore: () -> Unit,
    onOpenBelts: () -> Unit,
    viewModel: HomeViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val ext = MaterialTheme.extended
    val theme = LocalThemeController.current
    val systemDark = isSystemInDarkTheme()
    val darkNow = when (theme.mode) {
        ThemeMode.AUTO -> systemDark
        ThemeMode.LIGHT -> false
        ThemeMode.DARK -> true
    }

    // Captured once per composition of the screen: a clock that ticks would
    // recompose the greeting every minute for no gain.
    val dateLine = remember {
        LocalDate.now().format(DateTimeFormatter.ofPattern("EEEE · d MMM", Locale.ENGLISH))
    }
    val greeting = remember {
        when (LocalTime.now().hour) {
            in 0..11 -> "Morning"
            in 12..16 -> "Afternoon"
            else -> "Evening"
        }
    }

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        AppBar(title = "RollSense", brand = true) {
            BarIcon(Icons.Filled.Search, onOpenSearch, "Search")
            BarIcon(
                icon = if (darkNow) Icons.Filled.WbSunny else Icons.Filled.DarkMode,
                onClick = {
                    theme.setMode(if (darkNow) ThemeMode.LIGHT else ThemeMode.DARK)
                },
                contentDescription = "Toggle theme",
            )
        }

        Column(
            Modifier
                .weight(1f)
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 18.dp)
                .padding(bottom = 24.dp),
        ) {
            // --- greeting ---------------------------------------------------
            Column(Modifier.padding(top = 6.dp)) {
                Micro(dateLine)
                Spacer(Modifier.height(8.dp))
                Text(
                    // Signed in, the greeting is the one place the app says
                    // who it is talking to. A guest keeps the bare "Morning."
                    // rather than being addressed as "there".
                    text = state.greetingName?.let { "$greeting, $it." } ?: "$greeting.",
                    style = MaterialTheme.typography.displayMedium,
                    color = ext.text,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
                Spacer(Modifier.height(6.dp))
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(7.dp),
                ) {
                    Pill(
                        text = if (state.total > 0) "On device" else "Empty",
                        tone = PillTone.BRAND,
                        height = 19.dp,
                        fontSize = 9.5.sp,
                    )
                    Text(
                        text = "${state.total} techniques · ${state.positions.size} positions",
                        style = MaterialTheme.typography.bodySmall,
                        color = ext.text3,
                    )
                }
            }

            // --- offline status ---------------------------------------------
            if (state.total > 0) {
                Row(
                    modifier = Modifier
                        .padding(top = 14.dp)
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(11.dp))
                        .background(ext.emerald.copy(alpha = 0.09f))
                        .padding(horizontal = 11.dp, vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(7.dp),
                ) {
                    Icon(
                        Icons.Filled.Check,
                        contentDescription = null,
                        tint = ext.emerald,
                        modifier = Modifier.size(13.dp),
                    )
                    Text(
                        text = "Offline library ready — ${state.total} techniques on device",
                        style = MaterialTheme.typography.bodySmall.copy(
                            fontSize = 11.5.sp,
                            fontWeight = FontWeight.SemiBold,
                        ),
                        color = ext.emerald,
                    )
                }
            }

            // --- your progress ------------------------------------------------
            // One glance, no navigation: how far through the syllabus you are,
            // and what level that is. XP itself stays on the Profile screen —
            // the level number is the summary, the score is not the point.
            ProgressCard(state = state, onOpenBelts = onOpenBelts)

            // --- search field ------------------------------------------------
            Row(
                modifier = Modifier
                    .padding(top = 16.dp)
                    .fillMaxWidth()
                    .height(48.dp)
                    .clip(RoundedCornerShape(15.dp))
                    .background(MaterialTheme.colorScheme.surface)
                    .border(1.dp, ext.line2, RoundedCornerShape(15.dp))
                    .clickable(onClick = onOpenSearch)
                    .padding(horizontal = 14.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Icon(
                    Icons.Filled.Search,
                    contentDescription = null,
                    tint = ext.text3,
                    modifier = Modifier.size(18.dp),
                )
                Text(
                    text = "Technique, position or alias",
                    modifier = Modifier.weight(1f),
                    style = MaterialTheme.typography.bodyMedium.copy(fontSize = 13.5.sp),
                    color = ext.text3,
                )
                Box(
                    Modifier
                        .clip(RoundedCornerShape(5.dp))
                        .border(1.dp, ext.line2, RoundedCornerShape(5.dp))
                        .padding(horizontal = 5.dp, vertical = 2.dp),
                ) {
                    Text(
                        text = "EN · PT · JA",
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontSize = 10.sp,
                            letterSpacing = 0.4.sp,
                        ),
                        color = ext.text3,
                    )
                }
            }

            ResumeCard(
                state = state,
                onOpenTechnique = onOpenTechnique,
                onOpenExplore = onOpenExplore,
            )

            SectionHead(
                title = "Start from where you are",
                action = "Map",
                onAction = onOpenExplore,
            )

            LazyRow(
                horizontalArrangement = Arrangement.spacedBy(10.dp),
                contentPadding = PaddingValues(end = 4.dp),
            ) {
                items(state.startTiles, key = { it.slug }) { position ->
                    PositionTile(position = position, onClick = onOpenExplore)
                }
            }

            CoverageCard(state = state, onOpenBelts = onOpenBelts)
        }
    }
}

/**
 * The design's "resume route" card, backed by the last record opened on this
 * device. There is no per-user step progress in the API yet, so the card says
 * what it can actually know rather than inventing a session.
 */
@Composable
private fun ResumeCard(
    state: HomeUiState,
    onOpenTechnique: (String) -> Unit,
    onOpenExplore: () -> Unit,
) {
    val recent = state.recent

    // The gradient below is fixed (it does not follow the theme), so the text
    // on it must be fixed too. Using ext.text here made the title near-black
    // on near-black in the light theme.
    val onCard = MatText
    val onCardMuted = MatText3

    Box(
        modifier = Modifier
            .padding(top = 16.dp)
            .fillMaxWidth()
            .clip(RoundedCornerShape(22.dp))
            .background(
                Brush.linearGradient(listOf(Color(0xFF1B2140), Color(0xFF121728))),
            )
            .border(1.dp, Color(0x38818CF8), RoundedCornerShape(22.dp)),
    ) {
        Column(Modifier.padding(16.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Pill(
                    text = if (recent != null) "Pick up where you left off" else "Start here",
                    tone = PillTone.BRAND,
                    height = 24.dp,
                    fontSize = 10.sp,
                )
                if (recent != null) {
                    Text(
                        text = relativeTime(recent.openedAt),
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontSize = 10.5.sp,
                            letterSpacing = 0.sp,
                        ),
                        color = onCardMuted,
                    )
                }
            }

            Spacer(Modifier.height(11.dp))
            Text(
                text = recent?.name ?: "Nothing opened yet",
                style = MaterialTheme.typography.titleMedium,
                color = onCard,
            )
            Spacer(Modifier.height(7.dp))
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Icon(
                    Icons.Filled.Schedule,
                    contentDescription = null,
                    tint = onCardMuted,
                    modifier = Modifier.size(12.dp),
                )
                Text(
                    text = if (recent != null) {
                        "Cached on this device · opens without a signal"
                    } else {
                        "Open any technique and it will be waiting here."
                    },
                    style = MaterialTheme.typography.bodySmall.copy(fontSize = 11.5.sp),
                    color = onCardMuted,
                )
            }

            Spacer(Modifier.height(14.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                PrimaryButton(
                    text = if (recent != null) "Open" else "Browse techniques",
                    onClick = {
                        if (recent != null) onOpenTechnique(recent.slug) else onOpenExplore()
                    },
                    modifier = Modifier.weight(1f),
                )
                GhostButton(
                    text = "",
                    onClick = onOpenExplore,
                    icon = Icons.Filled.Map,
                    modifier = Modifier.width(46.dp),
                )
            }
        }
    }
}

/**
 * Headline progress: how much of the syllabus is learned, and what level that
 * is.
 *
 * The denominator is the server's syllabus count, not the number of techniques
 * this device has cached — a partly-synced phone would otherwise show a
 * flattering fraction (principle G2).
 */
@Composable
private fun ProgressCard(state: HomeUiState, onOpenBelts: () -> Unit) {
    val ext = MaterialTheme.extended
    val progress = state.progress
    val known = progress.techniqueTotal > 0

    SurfaceCard(modifier = Modifier.padding(top = 16.dp), radius = 18.dp) {
        Column(Modifier.padding(horizontal = 16.dp, vertical = 15.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Micro("Your progress")
                Pill(
                    text = "Level ${progress.level}",
                    tone = PillTone.BRAND,
                    height = 21.dp,
                    fontSize = 10.sp,
                )
            }
            Spacer(Modifier.height(9.dp))
            Text(
                text = when {
                    !known -> "Nothing marked yet"
                    progress.learnedCount == 0 -> "0 of ${progress.techniqueTotal} techniques learned"
                    else -> "${progress.learnedCount} of ${progress.techniqueTotal} techniques learned"
                },
                style = MaterialTheme.typography.titleMedium.copy(
                    fontSize = 15.5.sp,
                    fontWeight = FontWeight.SemiBold,
                ),
                color = ext.text,
            )
            Spacer(Modifier.height(11.dp))
            ProgressBar(fraction = progress.catalogueFraction)
            Spacer(Modifier.height(9.dp))
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(
                    // "List" means the in-progress list, so it must not read
                    // as a synonym for the learned count on the line above.
                    // With nothing in progress and something learned, say so
                    // instead of showing a zero.
                    text = when {
                        progress.learningCount > 0 -> "${progress.learningCount} in progress"
                        progress.learnedCount > 0 -> "Nothing in progress"
                        else -> "Nothing marked yet"
                    },
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.5.sp,
                        letterSpacing = 0.sp,
                    ),
                    color = ext.text3,
                )
                Text(
                    text = "By belt",
                    modifier = Modifier.clickable(onClick = onOpenBelts),
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.5.sp,
                        letterSpacing = 0.sp,
                        fontWeight = FontWeight.Bold,
                    ),
                    color = ext.brand,
                )
            }
        }
    }
}

@Composable
private fun PositionTile(position: Position, onClick: () -> Unit) {
    val ext = MaterialTheme.extended
    val accent = positionAccent(position.category)
    Column(
        modifier = Modifier
            .width(106.dp)
            .clip(RoundedCornerShape(17.dp))
            .background(MaterialTheme.colorScheme.surface)
            .border(1.dp, ext.line, RoundedCornerShape(17.dp))
            .clickable(onClick = onClick)
            .padding(12.dp),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(5.dp),
        ) {
            Box(
                Modifier
                    .size(6.dp)
                    .clip(RoundedCornerShape(2.dp))
                    .background(accent),
            )
            Text(
                text = position.category.uppercase(),
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 9.sp,
                    letterSpacing = 0.72.sp,
                ),
                color = accent,
                maxLines = 1,
            )
        }
        Spacer(Modifier.height(9.dp))
        Text(
            text = position.name,
            style = MaterialTheme.typography.titleSmall.copy(
                fontSize = 13.sp,
                fontWeight = FontWeight.SemiBold,
            ),
            color = ext.text,
            maxLines = 2,
        )
        Spacer(Modifier.height(5.dp))
        Text(
            text = "${position.outgoing} transitions out",
            style = MaterialTheme.typography.labelSmall.copy(
                fontSize = 10.5.sp,
                letterSpacing = 0.sp,
            ),
            color = ext.text3,
            maxLines = 1,
        )
    }
}

/**
 * Offline coverage: how much of the catalogue can be opened in full without a
 * signal.
 *
 * This is a different question from the progress card above. Progress is
 * measured against the syllabus, which the server publishes; coverage is
 * measured against what this device happens to hold, so its denominator is
 * the local row count and it is a property of the device, not of the learner.
 */
@Composable
private fun CoverageCard(state: HomeUiState, onOpenBelts: () -> Unit) {
    val ext = MaterialTheme.extended
    SurfaceCard(modifier = Modifier.padding(top = 18.dp), radius = 18.dp) {
        Column(Modifier.padding(horizontal = 16.dp, vertical = 15.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(
                    text = "Offline coverage",
                    style = MaterialTheme.typography.titleSmall.copy(fontSize = 13.5.sp),
                    color = ext.text,
                )
                Text(
                    text = "${state.detailed} / ${state.total}",
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 11.sp,
                        letterSpacing = 0.sp,
                    ),
                    color = ext.text3,
                )
            }
            Spacer(Modifier.height(11.dp))
            ProgressBar(fraction = state.coverage)
            Spacer(Modifier.height(9.dp))
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(
                    text = "Full records cached",
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.5.sp,
                        letterSpacing = 0.sp,
                    ),
                    color = ext.text3,
                )
                Text(
                    text = "Open belts",
                    modifier = Modifier.clickable(onClick = onOpenBelts),
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.5.sp,
                        letterSpacing = 0.sp,
                        fontWeight = FontWeight.Bold,
                    ),
                    color = ext.brand,
                )
            }
        }
    }
}

@Composable
private fun positionAccent(category: String): Color {
    val ext = MaterialTheme.extended
    val palette = listOf(ext.emerald, ext.sky, ext.violet, ext.amber, ext.teal, ext.rose)
    val index = (category.hashCode() and 0x7FFFFFFF) % palette.size
    return palette[index]
}

private fun relativeTime(openedAt: Long): String {
    if (openedAt <= 0L) return ""
    val minutes = (System.currentTimeMillis() - openedAt) / 60_000
    return when {
        minutes < 1 -> "just now"
        minutes < 60 -> "$minutes min ago"
        minutes < 60 * 24 -> "${minutes / 60} h ago"
        else -> "${minutes / (60 * 24)} d ago"
    }
}
