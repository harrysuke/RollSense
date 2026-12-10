package dev.rollsense.app.feature.position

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
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material3.CircularProgressIndicator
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
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.ui.IconSquare
import dev.rollsense.app.core.ui.Pill
import dev.rollsense.app.core.ui.PillTone
import dev.rollsense.app.core.ui.SectionHead
import dev.rollsense.app.core.ui.label
import dev.rollsense.app.core.ui.strokeColor

/**
 * A position on the graph: the node, not the edge.
 *
 * The "leaves from here" list opens the **technique** that produced each
 * transition, which is the move the learner actually practises. This is the
 * other half of review finding F1 — the technique screen's transitions lead
 * to positions, and positions lead back to techniques.
 */
@Composable
fun PositionScreen(
    onBack: () -> Unit,
    onOpenTechnique: (String) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: PositionViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val ext = MaterialTheme.extended
    val position = state.position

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
                text = when (position?.category) {
                    null -> "Position"
                    else -> position.category.lowercase().replaceFirstChar { it.uppercase() }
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
        }

        if (position == null) {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(
                    modifier = Modifier.size(28.dp),
                    strokeWidth = 2.dp,
                    color = ext.brand,
                )
            }
            return@Column
        }

        LazyColumn(
            contentPadding = PaddingValues(bottom = 24.dp),
        ) {
            item {
                Column(Modifier.padding(horizontal = 18.dp)) {
                    Spacer(Modifier.height(10.dp))
                    Text(
                        text = position.name,
                        style = MaterialTheme.typography.headlineSmall,
                        color = ext.text,
                    )
                    Spacer(Modifier.height(10.dp))
                    Row(
                        horizontalArrangement = Arrangement.spacedBy(6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Pill(
                            text = position.category.lowercase().replaceFirstChar { it.uppercase() },
                            tone = PillTone.BRAND,
                        )
                        Pill(text = position.context)
                    }
                }
            }

            if (position.description.isNotBlank()) {
                item {
                    Column(Modifier.padding(horizontal = 18.dp)) {
                        Spacer(Modifier.height(14.dp))
                        Text(
                            text = position.description,
                            style = MaterialTheme.typography.bodyMedium.copy(
                                fontSize = 13.sp,
                                lineHeight = 20.sp,
                            ),
                            color = ext.text2,
                        )
                    }
                }
            }

            item {
                SectionHead(
                    title = "Leaves from here",
                    action = "${state.leaving.size} techniques",
                )
            }

            if (state.leaving.isEmpty()) {
                item {
                    Column(Modifier.padding(horizontal = 18.dp)) {
                        Text(
                            text = "No techniques cached from this position yet. Open one of " +
                                "its techniques with a connection and they will appear here.",
                            style = MaterialTheme.typography.bodySmall.copy(fontSize = 11.5.sp),
                            color = ext.text3,
                        )
                    }
                }
            }

            itemsIndexed(state.leaving) { index, link ->
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clickable { onOpenTechnique(link.slug) }
                        .padding(horizontal = 18.dp, vertical = 9.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(9.dp),
                ) {
                    Box(
                        Modifier
                            .size(5.dp)
                            .clip(CircleShape)
                            .background(link.type.strokeColor()),
                    )
                    Text(
                        text = link.name,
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
                        text = link.type.label().uppercase(),
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontSize = 9.5.sp,
                            letterSpacing = 0.57.sp,
                        ),
                        color = ext.text3,
                    )
                    Icon(
                        Icons.Filled.ChevronRight,
                        contentDescription = null,
                        tint = ext.text3,
                        modifier = Modifier.size(14.dp),
                    )
                }
            }
        }
    }
}
