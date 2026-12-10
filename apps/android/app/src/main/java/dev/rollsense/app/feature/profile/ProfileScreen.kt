package dev.rollsense.app.feature.profile

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Login
import androidx.compose.material.icons.automirrored.filled.Logout
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.DarkMode
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Storage
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.rollsense.app.BuildConfig
import dev.rollsense.app.core.designsystem.LocalThemeController
import dev.rollsense.app.core.designsystem.ManropeFamily
import dev.rollsense.app.core.designsystem.ThemeMode
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.ProgressSnapshot
import dev.rollsense.app.core.ui.AppBar
import dev.rollsense.app.core.ui.BeltProgressBar
import dev.rollsense.app.core.ui.BeltSwatch
import dev.rollsense.app.core.ui.BrandLogo
import dev.rollsense.app.core.ui.Hairline
import dev.rollsense.app.core.ui.IconSquare
import dev.rollsense.app.core.ui.Micro
import dev.rollsense.app.core.ui.Pill
import dev.rollsense.app.core.ui.PillTone
import dev.rollsense.app.core.ui.PrimaryButton
import dev.rollsense.app.core.ui.SurfaceCard

@Composable
fun ProfileScreen(
    onOpenLogin: () -> Unit,
    viewModel: ProfileViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val ext = MaterialTheme.extended
    val theme = LocalThemeController.current

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        AppBar(title = "Profile") {
            IconSquare(Icons.Filled.Info, {}, contentDescription = "About")
        }

        LazyColumn(
            contentPadding = PaddingValues(start = 18.dp, end = 18.dp, bottom = 24.dp),
        ) {
            item {
                val session = state.session
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(top = 8.dp, bottom = 10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(13.dp),
                ) {
                    if (session == null) {
                        // Guest: the avatar is really the product mark, so show
                        // the real logo rather than an "RS" text placeholder.
                        BrandLogo(size = 56.dp)
                    } else {
                        // Gravatar for the account's email, with the initials
                        // tile underneath as the offline / not-yet-loaded fallback.
                        AvatarTile(
                            email = session.user.email,
                            displayName = session.user.displayName,
                            modifier = Modifier.size(56.dp),
                        )
                    }
                    Column(Modifier.weight(1f)) {
                        Text(
                            text = session?.user?.displayName ?: "Guest",
                            style = MaterialTheme.typography.titleMedium.copy(
                                fontFamily = ManropeFamily,
                                fontSize = 16.sp,
                            ),
                            color = ext.text,
                        )
                        Spacer(Modifier.height(4.dp))
                        Text(
                            text = session?.user?.email
                                ?: "Not signed in · everything works offline",
                            style = MaterialTheme.typography.labelSmall.copy(
                                fontSize = 11.5.sp,
                                letterSpacing = 0.sp,
                                fontWeight = FontWeight.Normal,
                            ),
                            color = ext.text3,
                        )
                    }
                    if (session != null) {
                        IconSquare(
                            icon = Icons.AutoMirrored.Filled.Logout,
                            onClick = { viewModel.signOut() },
                            contentDescription = "Sign out",
                        )
                    } else {
                        Pill(text = "Local", tone = PillTone.OK)
                    }
                }
                if (session == null) {
                    PrimaryButton(
                        text = "Sign in with Google",
                        onClick = onOpenLogin,
                        icon = Icons.AutoMirrored.Filled.Login,
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
                Spacer(Modifier.height(8.dp))
            }

            item {
                Row(
                    Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    Stat("${state.techniques}", "Techniques", Modifier.weight(1f))
                    Stat("${state.positions}", "Positions", Modifier.weight(1f))
                    Stat("${state.cached}", "Cached", Modifier.weight(1f))
                }
                Spacer(Modifier.height(16.dp))
            }

            item { Micro("Your progress") }
            item {
                Spacer(Modifier.height(9.dp))
                ProgressSummary(state.progress)
            }

            item { Micro("By belt", modifier = Modifier.padding(top = 20.dp)) }
            item {
                Spacer(Modifier.height(9.dp))
                BeltBreakdown(state.progress)
            }

            item { Micro("Offline", modifier = Modifier.padding(top = 20.dp)) }
            item {
                Spacer(Modifier.height(9.dp))
                SettingsGroup {
                    SettingRow(
                        icon = Icons.Filled.Storage,
                        title = "Offline library",
                        subtitle = "${state.techniques} techniques · ${state.cached} cached in full",
                    )
                    SettingRow(
                        icon = Icons.Filled.Search,
                        title = "Local search index",
                        subtitle = "FTS over names, aliases and summaries",
                        trailing = {
                            Text(
                                text = "READY",
                                style = MaterialTheme.typography.labelSmall.copy(
                                    fontSize = 10.sp,
                                    letterSpacing = 0.5.sp,
                                ),
                                color = ext.emerald,
                            )
                        },
                    )
                }
            }

            item { Micro("Appearance", modifier = Modifier.padding(top = 20.dp)) }
            item {
                Spacer(Modifier.height(9.dp))
                SettingsGroup {
                    SettingRow(
                        icon = Icons.Filled.DarkMode,
                        title = "Theme",
                        subtitle = when (theme.mode) {
                            ThemeMode.AUTO -> "Matches the system"
                            ThemeMode.LIGHT -> "Always light"
                            ThemeMode.DARK -> "Always dark"
                        },
                        trailing = {
                            MiniSeg(
                                selected = theme.mode,
                                onSelect = theme.setMode,
                            )
                        },
                    )
                    SettingRow(
                        icon = Icons.Filled.Info,
                        title = "About & licences",
                        subtitle = "v${BuildConfig.VERSION_NAME} · data provenance",
                    )
                }
            }
        }
    }
}

/**
 * The audit view of the learner's own progress.
 *
 * This is the only surface that shows XP. The level number is a summary; the
 * score behind it is not the point, and putting XP on the Home screen would
 * imply that it was (design doc §4.2).
 */
@Composable
private fun ProgressSummary(progress: ProgressSnapshot) {
    val ext = MaterialTheme.extended
    SurfaceCard(radius = 16.dp) {
        Column(Modifier.padding(16.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Column {
                    Micro("Level")
                    Spacer(Modifier.height(4.dp))
                    Text(
                        text = "${progress.level}",
                        style = MaterialTheme.typography.titleLarge.copy(
                            fontFamily = ManropeFamily,
                            fontWeight = FontWeight.ExtraBold,
                            fontSize = 30.sp,
                        ),
                        color = ext.text,
                    )
                }
                Column(horizontalAlignment = Alignment.End) {
                    Text(
                        text = "${progress.xp} XP",
                        style = MaterialTheme.typography.titleSmall.copy(
                            fontSize = 14.sp,
                            fontWeight = FontWeight.SemiBold,
                        ),
                        color = ext.brand,
                    )
                    Spacer(Modifier.height(3.dp))
                    Text(
                        text = "${progress.xpToNextLevel} to level ${progress.level + 1}",
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontSize = 10.5.sp,
                            letterSpacing = 0.sp,
                            fontWeight = FontWeight.Normal,
                        ),
                        color = ext.text3,
                    )
                }
            }

            Spacer(Modifier.height(14.dp))
            Hairline()
            Spacer(Modifier.height(14.dp))

            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Stat("${progress.streak}", "Day streak", Modifier.weight(1f))
                Stat("${progress.bestStreak}", "Best streak", Modifier.weight(1f))
                Stat("${progress.learnedCount}", "Learned", Modifier.weight(1f))
            }

            Spacer(Modifier.height(14.dp))
            Text(
                text = "Progress lives on this device. It is not uploaded, it does not " +
                    "follow your account, and it is not compared to anyone else's.",
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 10.5.sp,
                    lineHeight = 15.sp,
                    letterSpacing = 0.sp,
                    fontWeight = FontWeight.Normal,
                ),
                color = ext.text3,
            )
        }
    }
}

/**
 * The per-belt breakdown.
 *
 * Only belts the learner has actually touched are listed: a wall of zeros is
 * noise, and the point of this block is to answer "where am I weakest?".
 */
@Composable
private fun BeltBreakdown(progress: ProgressSnapshot) {
    val ext = MaterialTheme.extended
    val belts = progress.beltsWithProgress

    if (belts.isEmpty()) {
        SurfaceCard(radius = 16.dp) {
            Column(Modifier.padding(16.dp)) {
                Text(
                    text = "Nothing marked yet. Open a technique and mark it — the " +
                        "breakdown fills in as you go.",
                    style = MaterialTheme.typography.bodySmall.copy(fontSize = 12.sp),
                    color = ext.text3,
                )
            }
        }
        return
    }

    SurfaceCard(radius = 16.dp) {
        Column(Modifier.padding(16.dp)) {
            belts.forEach { belt ->
                val total = progress.totalsByBelt[belt] ?: 0
                val learned = progress.learnedByBelt[belt] ?: 0
                val learning = progress.learningByBelt[belt] ?: 0
                Row(
                    Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    BeltSwatch(belt = belt, width = 18)
                    Column(Modifier.weight(1f)) {
                        Row(
                            Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text(
                                text = belt.name.lowercase().replaceFirstChar { it.uppercase() },
                                style = MaterialTheme.typography.bodyMedium.copy(
                                    fontSize = 13.sp,
                                    fontWeight = FontWeight.SemiBold,
                                ),
                                color = ext.text,
                            )
                            Text(
                                text = "$learned / $total",
                                style = MaterialTheme.typography.labelSmall.copy(
                                    fontSize = 11.sp,
                                    letterSpacing = 0.sp,
                                    fontWeight = FontWeight.SemiBold,
                                ),
                                color = ext.text2,
                            )
                        }
                        Spacer(Modifier.height(6.dp))
                        BeltProgressBar(
                            learnedFraction = progress.beltFraction(belt),
                            learningFraction = progress.beltLearningFraction(belt),
                        )
                        if (learning > 0) {
                            Spacer(Modifier.height(4.dp))
                            Text(
                                text = "$learning on your list",
                                style = MaterialTheme.typography.labelSmall.copy(
                                    fontSize = 9.5.sp,
                                    letterSpacing = 0.sp,
                                    fontWeight = FontWeight.Normal,
                                ),
                                color = ext.emerald.copy(alpha = 0.85f),
                            )
                        }
                    }
                }
                if (belt != belts.last()) {
                    Spacer(Modifier.height(14.dp))
                    Hairline()
                    Spacer(Modifier.height(14.dp))
                }
            }
        }
    }
}

@Composable
private fun Stat(value: String, label: String, modifier: Modifier = Modifier) {    val ext = MaterialTheme.extended
    Column(
        modifier = modifier
            .clip(RoundedCornerShape(14.dp))
            .background(MaterialTheme.colorScheme.surface)
            .border(1.dp, ext.line, RoundedCornerShape(14.dp))
            .padding(12.dp),
    ) {
        Text(
            text = value,
            style = MaterialTheme.typography.titleLarge.copy(
                fontFamily = ManropeFamily,
                fontWeight = FontWeight.ExtraBold,
                fontSize = 19.sp,
            ),
            color = ext.text,
        )
        Spacer(Modifier.height(2.dp))
        Text(
            text = label,
            style = MaterialTheme.typography.labelSmall.copy(
                fontSize = 10.sp,
                letterSpacing = 0.2.sp,
                fontWeight = FontWeight.Normal,
            ),
            color = ext.text3,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
    }
}

@Composable
private fun SettingsGroup(content: @Composable ColumnScope.() -> Unit) {
    SurfaceCard(radius = 16.dp) {
        content()
    }
}

@Composable
private fun SettingRow(
    icon: ImageVector,
    title: String,
    subtitle: String,
    divider: Boolean = true,
    trailing: @Composable (() -> Unit)? = null,
) {
    val ext = MaterialTheme.extended
    Column {
        if (divider) {
            Box(
                Modifier
                    .fillMaxWidth()
                    .height(1.dp)
                    .background(ext.line),
            )
        }
        Row(
            Modifier
                .fillMaxWidth()
                .padding(horizontal = 13.dp, vertical = 13.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(11.dp),
        ) {
            Box(
                Modifier
                    .size(29.dp)
                    .clip(RoundedCornerShape(9.dp))
                    .background(ext.surface2),
                contentAlignment = Alignment.Center,
            ) {
                Icon(icon, contentDescription = null, tint = ext.text2, modifier = Modifier.size(15.dp))
            }
            Column(Modifier.weight(1f)) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.bodyMedium.copy(
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                    ),
                    color = ext.text,
                    maxLines = 1,
                )
                Text(
                    text = subtitle,
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.5.sp,
                        letterSpacing = 0.sp,
                        fontWeight = FontWeight.Normal,
                    ),
                    color = ext.text3,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            if (trailing != null) {
                trailing()
            } else {
                Icon(
                    Icons.Filled.ChevronRight,
                    contentDescription = null,
                    tint = ext.text3,
                    modifier = Modifier.size(16.dp),
                )
            }
        }
    }
}

@Composable
private fun MiniSeg(selected: ThemeMode, onSelect: (ThemeMode) -> Unit) {
    val ext = MaterialTheme.extended
    val options = listOf(
        ThemeMode.AUTO to "Auto",
        ThemeMode.LIGHT to "Light",
        ThemeMode.DARK to "Dark",
    )
    Row(
        Modifier
            .clip(RoundedCornerShape(8.dp))
            .background(ext.surface2)
            .border(1.dp, ext.line, RoundedCornerShape(8.dp))
            .padding(2.dp),
        horizontalArrangement = Arrangement.spacedBy(2.dp),
    ) {
        options.forEach { (mode, label) ->
            val on = mode == selected
            Box(
                Modifier
                    .clip(RoundedCornerShape(6.dp))
                    .then(if (on) Modifier.background(ext.surface3) else Modifier)
                    .clickable { onSelect(mode) }
                    .padding(horizontal = 7.dp, vertical = 4.dp),
            ) {
                Text(
                    text = label,
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.sp,
                        letterSpacing = 0.sp,
                        fontWeight = FontWeight.SemiBold,
                    ),
                    color = if (on) ext.text else ext.text3,
                )
            }
        }
    }
}
