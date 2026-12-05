package dev.rollsense.app.feature.technique

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.rollsense.app.core.model.Step
import dev.rollsense.app.core.model.Technique
import dev.rollsense.app.core.model.Transition
import dev.rollsense.app.core.model.VideoRef
import dev.rollsense.app.core.ui.BeltBadge
import dev.rollsense.app.core.ui.LegalityBadge
import dev.rollsense.app.core.ui.TypeBadge

@Composable
fun TechniqueScreen(
    onBack: () -> Unit,
    onOpenTechnique: (String) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: TechniqueViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()

    Column(modifier = modifier.fillMaxSize().statusBarsPadding()) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            IconButton(onClick = onBack) {
                Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back")
            }
        }

        when (val current = state) {
            is TechniqueUiState.Loading -> CenterMessage("Loading the reviewed record…")

            is TechniqueUiState.Failed -> Column(
                modifier = Modifier.fillMaxSize().padding(32.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = if ((current.error as? dev.rollsense.app.core.model.ApiError.Http)?.status == 404) {
                        "This technique is no longer in the reviewed catalogue."
                    } else {
                        current.error.message
                    },
                    style = MaterialTheme.typography.titleMedium,
                    color = MaterialTheme.colorScheme.onBackground,
                )
                if (current.error.retryable) {
                    Spacer(Modifier.height(16.dp))
                    Button(onClick = viewModel::refresh) { Text("Retry") }
                }
            }

            is TechniqueUiState.Partial -> TechniqueBody(
                technique = current.technique,
                refreshing = current.refreshing,
                offline = true,
                partial = true,
                onRetry = viewModel::refresh,
                onOpenTechnique = onOpenTechnique,
            )

            is TechniqueUiState.Ready -> TechniqueBody(
                technique = current.technique,
                refreshing = current.refreshing,
                offline = current.offline,
                partial = false,
                onRetry = viewModel::refresh,
                onOpenTechnique = onOpenTechnique,
            )
        }
    }
}

@Composable
private fun CenterMessage(text: String) {
    Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
        Text(
            text = text,
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

@Composable
private fun TechniqueBody(
    technique: Technique,
    refreshing: Boolean,
    offline: Boolean,
    partial: Boolean,
    onRetry: () -> Unit,
    onOpenTechnique: (String) -> Unit,
) {
    val context = LocalContext.current

    LazyColumn(modifier = Modifier.fillMaxSize()) {
        item {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 20.dp)
                    .clip(RoundedCornerShape(20.dp))
                    .background(
                        Brush.verticalGradient(
                            listOf(
                                MaterialTheme.colorScheme.primaryContainer,
                                MaterialTheme.colorScheme.surface,
                            ),
                        ),
                    )
                    .padding(20.dp),
            ) {
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    technique.styles.take(3).forEach { style ->
                        Text(
                            text = style,
                            style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.primary,
                        )
                    }
                }
                Spacer(Modifier.height(10.dp))
                Text(
                    text = technique.name,
                    style = MaterialTheme.typography.displayMedium,
                    color = MaterialTheme.colorScheme.onSurface,
                )
                Spacer(Modifier.height(8.dp))
                Text(
                    text = technique.summary,
                    style = MaterialTheme.typography.bodyLarge,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Spacer(Modifier.height(12.dp))
                Row(
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    BeltBadge(technique.beltCategory)
                    MetaChip(technique.difficulty.name.lowercase())
                    MetaChip("risk ${technique.riskLevel.name.lowercase()}")
                }
            }
        }

        if (offline) {
            item {
                Column(modifier = Modifier.padding(horizontal = 20.dp, vertical = 10.dp)) {
                    Text(
                        text = if (partial) {
                            "Only the catalogue entry is stored on this device. Connect once to cache the full record."
                        } else {
                            "Showing the offline copy. Pull to refresh when you have a connection."
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.tertiary,
                    )
                    if (partial) {
                        Spacer(Modifier.height(8.dp))
                        Button(onClick = onRetry) { Text("Fetch full record") }
                    }
                }
            }
        }

        if (technique.videos.isNotEmpty()) {
            item {
                SectionHeader("Reviewed video references")
                Column(
                    modifier = Modifier.padding(horizontal = 20.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    technique.videos.forEach { video ->
                        VideoCard(video = video) {
                            runCatching {
                                context.startActivity(
                                    Intent(Intent.ACTION_VIEW, Uri.parse(video.watchUrl())),
                                )
                            }
                        }
                    }
                }
            }
        }

        val paragraphs = remember(technique.descriptionMd) { paragraphs(technique.descriptionMd) }
        if (paragraphs.isNotEmpty()) {
            item {
                SectionHeader("Overview")
                Column(modifier = Modifier.padding(horizontal = 20.dp)) {
                    paragraphs.forEach { paragraph ->
                        Text(
                            text = paragraph,
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(bottom = 10.dp),
                        )
                    }
                }
            }
        }

        if (technique.steps.isNotEmpty()) {
            item { SectionHeader("Step by step") }
            items(technique.steps.size) { index ->
                StepRow(technique.steps[index])
            }
        }

        if (technique.transitions.isNotEmpty()) {
            item { SectionHeader("Transitions") }
            items(technique.transitions.size) { index ->
                TransitionRow(technique.transitions[index])
            }
        }

        if (technique.ruleSets.isNotEmpty()) {
            item {
                SectionHeader("Rules and legality")
                Column(
                    modifier = Modifier.padding(horizontal = 20.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    technique.ruleSets.forEach { rule ->
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(
                                text = rule.code.replace('_', ' '),
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurface,
                                modifier = Modifier.weight(1f),
                            )
                            LegalityBadge(rule.legality)
                        }
                    }
                }
            }
        }

        if (technique.aliases.isNotEmpty()) {
            item {
                SectionHeader("Names and aliases")
                Column(
                    modifier = Modifier.padding(horizontal = 20.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    technique.aliases.groupBy { it.language }.forEach { (language, aliases) ->
                        Text(
                            text = "$language · ${aliases.joinToString(" · ") { it.text }}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }

        if (technique.links.isNotEmpty()) {
            item { SectionHeader("Chains and follow-ups") }
            items(technique.links.size) { index ->
                val link = technique.links[index]
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { onOpenTechnique(link.slug) }
                        .padding(horizontal = 20.dp, vertical = 12.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        text = link.name,
                        style = MaterialTheme.typography.bodyLarge,
                        color = MaterialTheme.colorScheme.onSurface,
                        modifier = Modifier.weight(1f),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = link.relation.replace('_', ' ').lowercase(),
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.primary,
                    )
                }
            }
        }

        item { Spacer(Modifier.height(32.dp)) }
    }
}

@Composable
private fun MetaChip(text: String) {
    Text(
        text = text,
        style = MaterialTheme.typography.labelSmall,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
        modifier = Modifier
            .clip(RoundedCornerShape(6.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .padding(horizontal = 7.dp, vertical = 3.dp),
    )
}

@Composable
private fun SectionHeader(title: String) {
    Column(modifier = Modifier.padding(top = 22.dp, bottom = 10.dp)) {
        Text(
            text = title,
            style = MaterialTheme.typography.titleMedium,
            color = MaterialTheme.colorScheme.onBackground,
            modifier = Modifier.padding(horizontal = 20.dp),
        )
        Spacer(Modifier.height(8.dp))
        HorizontalDivider(
            modifier = Modifier.padding(horizontal = 20.dp),
            color = MaterialTheme.colorScheme.outlineVariant,
        )
    }
}

@Composable
private fun VideoCard(video: VideoRef, onWatch: () -> Unit) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(14.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClick = onWatch),
    ) {
        // Placeholder facade. ADR-0008 keeps media lazy: no player, no preload.
        // Replace with a Coil AsyncImage of video.thumbnailUrl before release.
        Box(
            modifier = Modifier.fillMaxWidth().aspectRatio(16f / 9f),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                imageVector = Icons.Filled.PlayArrow,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Column(modifier = Modifier.padding(12.dp)) {
            Text(
                text = video.title.ifBlank { "Reviewed reference" },
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(Modifier.height(4.dp))
            Text(
                text = buildString {
                    append(video.channelName.ifBlank { "YouTube" })
                    if (video.startSeconds > 0) append(" · from ${formatTime(video.startSeconds)}")
                },
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

@Composable
private fun StepRow(step: Step) {
    Row(modifier = Modifier.padding(horizontal = 20.dp, vertical = 6.dp)) {
        Text(
            text = step.ordinal.toString(),
            style = MaterialTheme.typography.labelMedium,
            color = MaterialTheme.colorScheme.primary,
            modifier = Modifier.width(24.dp),
        )
        Text(
            text = step.textMd,
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

@Composable
private fun TransitionRow(transition: Transition) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = "${transition.fromName} → ${transition.toName}",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurface,
            )
        }
        Spacer(Modifier.width(8.dp))
        TypeBadge(transition.type)
    }
}

private fun paragraphs(markdown: String): List<String> =
    markdown.split(Regex("\\n\\s*\\n"))
        .map { it.replace("**", "").replace("\n", " ").trim() }
        .filter { it.isNotEmpty() }

private fun formatTime(seconds: Int): String {
    val minutes = seconds / 60
    val remainder = seconds % 60
    return "%d:%02d".format(minutes, remainder)
}
