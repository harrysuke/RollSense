package dev.rollsense.app.feature.techniques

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
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.FilterList
import androidx.compose.material.icons.filled.Search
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
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.Difficulty
import dev.rollsense.app.core.model.TechniqueStub
import dev.rollsense.app.core.ui.AppBar
import dev.rollsense.app.core.ui.BarIcon
import dev.rollsense.app.core.ui.FilterChip
import dev.rollsense.app.core.ui.IconTile
import dev.rollsense.app.core.ui.Segmented
import dev.rollsense.app.core.ui.dotColor
import dev.rollsense.app.core.ui.label

private val difficultyOptions = listOf(
    null to "All",
    Difficulty.BEGINNER to "Beginner",
    Difficulty.INTERMEDIATE to "Inter.",
    Difficulty.ADVANCED to "Adv.",
)

@Composable
fun TechniquesScreen(
    onOpenSearch: () -> Unit,
    onOpenTechnique: (String) -> Unit,
    viewModel: TechniquesViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val ext = MaterialTheme.extended

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        AppBar(title = "Techniques") {
            BarIcon(Icons.Filled.Search, onOpenSearch, "Search")
            BarIcon(Icons.Filled.FilterList, {}, "Filter")
        }

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(start = 18.dp, end = 18.dp, bottom = 24.dp),
        ) {
            item {
                Segmented(
                    options = difficultyOptions,
                    selected = state.difficulty,
                    onSelect = viewModel::setDifficulty,
                    modifier = Modifier.padding(bottom = 12.dp),
                )
            }

            item {
                LazyRow(
                    horizontalArrangement = Arrangement.spacedBy(7.dp),
                    contentPadding = PaddingValues(bottom = 12.dp),
                ) {
                    item {
                        FilterChip(
                            label = "${state.filtered.size} total",
                            selected = state.belt == null,
                            onClick = { viewModel.setBelt(null) },
                        )
                    }
                    items(Belt.entries.filter { it != Belt.UNKNOWN && it != Belt.RED }) { belt ->
                        FilterChip(
                            label = belt.name.lowercase().replaceFirstChar { it.uppercase() },
                            selected = state.belt == belt,
                            onClick = { viewModel.setBelt(if (state.belt == belt) null else belt) },
                        )
                    }
                }
            }

            state.groups.forEach { (belt, rows) ->
                item(key = "head-${belt.name}") {
                    GroupHead(belt = belt, count = rows.size)
                }
                items(rows, key = { it.slug }) { stub ->
                    TechniqueRow(stub = stub, onClick = { onOpenTechnique(stub.slug) })
                }
            }

            if (state.loaded && state.groups.isEmpty()) {
                item {
                    Column(
                        Modifier
                            .fillMaxWidth()
                            .padding(top = 40.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        Text(
                            text = "No techniques match that filter",
                            style = MaterialTheme.typography.bodyLarge,
                            color = ext.text2,
                        )
                        Spacer(Modifier.height(6.dp))
                        Text(
                            text = "Try another belt or difficulty.",
                            style = MaterialTheme.typography.bodySmall,
                            color = ext.text3,
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun LetterTile(name: String, accent: androidx.compose.ui.graphics.Color) {
    Box(
        modifier = Modifier
            .size(34.dp)
            .clip(RoundedCornerShape(10.dp))
            .background(accent.copy(alpha = 0.12f)),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = name.take(1).uppercase(),
            style = MaterialTheme.typography.titleSmall.copy(
                fontFamily = dev.rollsense.app.core.designsystem.ManropeFamily,
                fontWeight = FontWeight.ExtraBold,
                fontSize = 15.sp,
            ),
            color = accent,
        )
    }
}

@Composable
private fun GroupHead(belt: Belt, count: Int) {
    val ext = MaterialTheme.extended
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(top = 11.dp, bottom = 7.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text(
            text = "${belt.name.lowercase().replaceFirstChar { it.uppercase() }} belt",
            style = MaterialTheme.typography.labelMedium.copy(letterSpacing = 1.0.sp),
            color = ext.text3,
        )
        Box(
            Modifier
                .weight(1f)
                .height(1.dp)
                .background(ext.line),
        )
        Text(
            text = count.toString(),
            style = MaterialTheme.typography.labelSmall.copy(
                fontSize = 10.5.sp,
                letterSpacing = 0.sp,
            ),
            color = ext.text3,
        )
    }
}

@Composable
private fun TechniqueRow(stub: TechniqueStub, onClick: () -> Unit) {
    val ext = MaterialTheme.extended
    val accent = BeltColors.background(stub.beltCategory).let {
        // A white belt swatch is invisible on a dark row; use the brand tint for
        // the icon tile so every row has a visible anchor.
        if (stub.beltCategory == Belt.WHITE) ext.brand else it
    }

    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .clickable(onClick = onClick)
            .padding(vertical = 11.dp, horizontal = 2.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(11.dp),
    ) {
        LetterTile(name = stub.name, accent = accent)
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
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Box(
                    Modifier
                        .size(5.dp)
                        .clip(CircleShape)
                        .background(stub.difficulty.dotColor()),
                )
                Text(
                    text = stub.difficulty.label(),
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 11.sp,
                        letterSpacing = 0.sp,
                    ),
                    color = ext.text3,
                )
                if (stub.summary.isNotBlank()) {
                    Text(
                        text = "·",
                        style = MaterialTheme.typography.labelSmall.copy(fontSize = 11.sp),
                        color = ext.text3,
                    )
                    Text(
                        text = stub.summary,
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontSize = 11.sp,
                            letterSpacing = 0.sp,
                            fontWeight = FontWeight.Normal,
                        ),
                        color = ext.text3,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }
        Icon(
            Icons.Filled.ChevronRight,
            contentDescription = null,
            tint = ext.text3,
            modifier = Modifier.size(16.dp),
        )
    }
}
