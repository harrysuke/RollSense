package dev.rollsense.app.feature.search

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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.rollsense.app.core.data.SearchSource
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.SearchHit
import dev.rollsense.app.core.ui.BeltBadge
import dev.rollsense.app.core.ui.DotPill
import dev.rollsense.app.core.ui.IconTile
import dev.rollsense.app.core.ui.Micro
import dev.rollsense.app.core.ui.Pill
import dev.rollsense.app.core.ui.PillTone
import dev.rollsense.app.core.ui.dotColor
import dev.rollsense.app.core.ui.icon
import dev.rollsense.app.core.ui.label
import dev.rollsense.app.core.ui.strokeColor
import dev.rollsense.app.core.model.TransitionType

@Composable
fun SearchScreen(
    onOpenTechnique: (String) -> Unit,
    onBack: () -> Unit,
    viewModel: SearchViewModel = hiltViewModel(),
) {
    val query by viewModel.query.collectAsStateWithLifecycle()
    val state by viewModel.state.collectAsStateWithLifecycle()
    val catalogue by viewModel.catalogue.collectAsStateWithLifecycle()
    val ext = MaterialTheme.extended

    val focusRequester = remember { FocusRequester() }
    val keyboard = LocalSoftwareKeyboardController.current

    // Search is a destination, not a tab: arriving here means the user wants to
    // type, so the field takes focus and the keyboard comes up once.
    LaunchedEffect(Unit) {
        runCatching { focusRequester.requestFocus() }
    }

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        Row(
            Modifier
                .fillMaxWidth()
                .padding(horizontal = 18.dp, vertical = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            // Focus ring: brand border plus a soft halo, as in the design.
            Row(
                modifier = Modifier
                    .weight(1f)
                    .height(44.dp)
                    .clip(RoundedCornerShape(13.dp))
                    .background(MaterialTheme.colorScheme.surface)
                    .border(1.dp, ext.brand, RoundedCornerShape(13.dp))
                    .padding(horizontal = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(9.dp),
            ) {
                Icon(
                    Icons.Filled.Search,
                    contentDescription = null,
                    tint = ext.text3,
                    modifier = Modifier.size(17.dp),
                )
                Box(Modifier.weight(1f)) {
                    if (query.isEmpty()) {
                        Text(
                            text = "Technique, position or alias",
                            style = MaterialTheme.typography.bodyLarge.copy(fontSize = 14.5.sp),
                            color = ext.text3,
                        )
                    }
                    BasicTextField(
                        value = query,
                        onValueChange = { viewModel.onQueryChange(it) },
                        modifier = Modifier
                            .fillMaxWidth()
                            .focusRequester(focusRequester),
                        singleLine = true,
                        textStyle = MaterialTheme.typography.bodyLarge.copy(
                            fontSize = 14.5.sp,
                            fontWeight = FontWeight.Medium,
                            color = ext.text,
                        ),
                        cursorBrush = SolidColor(ext.brand),
                        keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                        keyboardActions = KeyboardActions(
                            onSearch = {
                                viewModel.onQueryChange(query, immediate = true)
                                keyboard?.hide()
                            },
                        ),
                    )
                }
                if (query.isNotEmpty()) {
                    Icon(
                        Icons.Filled.Close,
                        contentDescription = "Clear",
                        tint = ext.text3,
                        modifier = Modifier
                            .size(17.dp)
                            .clickable { viewModel.clear() },
                    )
                }
            }
            Text(
                text = "Cancel",
                modifier = Modifier.clickable(onClick = onBack),
                style = MaterialTheme.typography.labelLarge.copy(fontSize = 13.5.sp),
                color = ext.brand,
            )
        }

        when (val current = state) {
            is SearchUiState.Idle -> IdleBody(catalogue, onOpenTechnique)

            is SearchUiState.Loading -> Box(
                Modifier.fillMaxSize(),
                contentAlignment = Alignment.Center,
            ) {
                CircularProgressIndicator(
                    modifier = Modifier.size(26.dp),
                    strokeWidth = 2.dp,
                    color = ext.brand,
                )
            }

            is SearchUiState.Empty -> Column(
                Modifier
                    .fillMaxSize()
                    .padding(32.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = "No reviewed record matches “${current.query}”",
                    style = MaterialTheme.typography.titleSmall,
                    color = ext.text,
                )
                Spacer(Modifier.height(6.dp))
                Text(
                    text = "Try an English, Portuguese or Japanese name.",
                    style = MaterialTheme.typography.bodySmall,
                    color = ext.text3,
                )
            }

            is SearchUiState.Failed -> Column(
                Modifier
                    .fillMaxSize()
                    .padding(32.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = current.error.message,
                    style = MaterialTheme.typography.titleSmall,
                    color = ext.text,
                )
                Spacer(Modifier.height(6.dp))
                Text(
                    text = "Search fell back to the local index and found nothing.",
                    style = MaterialTheme.typography.bodySmall,
                    color = ext.text3,
                )
            }

            is SearchUiState.Results -> ResultsBody(
                hits = current.hits,
                source = current.source,
                aliases = current.aliases,
                onOpenTechnique = onOpenTechnique,
            )
        }
    }
}

@Composable
private fun ResultsBody(
    hits: List<SearchHit>,
    source: SearchSource,
    aliases: List<String>,
    onOpenTechnique: (String) -> Unit,
) {
    val ext = MaterialTheme.extended

    LazyColumn(
        contentPadding = PaddingValues(start = 18.dp, end = 18.dp, bottom = 24.dp),
    ) {
        if (aliases.isNotEmpty()) {
            item {
                LazyRow(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(top = 14.dp, bottom = 4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(7.dp),
                ) {
                    item { Micro("Searched as") }
                    items(aliases.take(3)) { alias ->
                        Box(
                            Modifier
                                .clip(RoundedCornerShape(8.dp))
                                .background(ext.brandSoft)
                                .padding(horizontal = 10.dp, vertical = 5.dp),
                        ) {
                            Text(
                                text = alias,
                                style = MaterialTheme.typography.labelSmall.copy(
                                    fontSize = 11.5.sp,
                                    letterSpacing = 0.sp,
                                    fontWeight = FontWeight.SemiBold,
                                ),
                                color = ext.brand,
                            )
                        }
                    }
                }
            }
        }

        item {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(top = 18.dp, bottom = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Micro("Techniques · ${hits.size}")
                if (source == SearchSource.LOCAL) {
                    Pill(text = "Offline index", tone = PillTone.WARN, height = 20.dp, fontSize = 9.5.sp)
                }
            }
        }

        items(hits.size) { index ->
            val hit = hits[index]
            ResultRow(
                hit = hit,
                best = index == 0,
                onClick = { onOpenTechnique(hit.slug) },
            )
        }
    }
}

@Composable
private fun ResultRow(hit: SearchHit, best: Boolean, onClick: () -> Unit) {
    val ext = MaterialTheme.extended
    Row(
        Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp)
            .clip(RoundedCornerShape(14.dp))
            .then(
                if (best) {
                    Modifier
                        .background(MaterialTheme.colorScheme.surface)
                        .border(1.dp, ext.line, RoundedCornerShape(14.dp))
                } else {
                    Modifier
                },
            )
            .clickable(onClick = onClick)
            .padding(12.dp),
        verticalAlignment = Alignment.Top,
        horizontalArrangement = Arrangement.spacedBy(11.dp),
    ) {
        IconTile(
            icon = TransitionType.SUBMISSION.icon(),
            tint = ext.rose,
        )
        Column(Modifier.weight(1f)) {
            Text(
                text = hit.name,
                style = MaterialTheme.typography.titleSmall.copy(
                    fontSize = 14.sp,
                    fontWeight = FontWeight.SemiBold,
                ),
                color = ext.text,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            if (hit.summary.isNotBlank()) {
                Spacer(Modifier.height(3.dp))
                Text(
                    text = hit.summary,
                    style = MaterialTheme.typography.bodySmall.copy(
                        fontSize = 11.5.sp,
                        lineHeight = 16.sp,
                    ),
                    color = ext.text3,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            Spacer(Modifier.height(7.dp))
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                BeltBadge(hit.beltCategory)
                if (best) {
                    Pill(
                        text = "Best match",
                        tone = PillTone.BRAND,
                        height = 19.dp,
                        fontSize = 9.5.sp,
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

/** Idle state: nothing typed yet, so show what the device already holds. */
@Composable
private fun IdleBody(
    catalogue: List<dev.rollsense.app.core.model.TechniqueStub>,
    onOpenTechnique: (String) -> Unit,
) {
    val ext = MaterialTheme.extended
    LazyColumn(
        contentPadding = PaddingValues(start = 18.dp, end = 18.dp, bottom = 24.dp),
    ) {
        item {
            Spacer(Modifier.height(18.dp))
            Micro("In the catalogue · ${catalogue.size}")
            Spacer(Modifier.height(9.dp))
        }

        items(catalogue.take(6)) { stub ->
            Row(
                Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(12.dp))
                    .clickable { onOpenTechnique(stub.slug) }
                    .padding(vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(11.dp),
            ) {
                Box(
                    Modifier
                        .size(5.dp)
                        .clip(RoundedCornerShape(2.dp))
                        .background(stub.difficulty.dotColor()),
                )
                Text(
                    text = stub.name,
                    modifier = Modifier.weight(1f),
                    style = MaterialTheme.typography.bodyMedium.copy(
                        fontSize = 13.5.sp,
                        fontWeight = FontWeight.Medium,
                    ),
                    color = ext.text,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    text = stub.difficulty.label(),
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.5.sp,
                        letterSpacing = 0.sp,
                        fontWeight = FontWeight.Normal,
                    ),
                    color = ext.text3,
                )
            }
        }
    }
}
