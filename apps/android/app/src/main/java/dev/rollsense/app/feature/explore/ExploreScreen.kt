package dev.rollsense.app.feature.explore

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material.icons.filled.SwapHoriz
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.rollsense.app.core.designsystem.ManropeFamily
import dev.rollsense.app.core.designsystem.extended
import dev.rollsense.app.core.model.Position
import dev.rollsense.app.core.model.Route
import dev.rollsense.app.core.model.TransitionType
import dev.rollsense.app.core.ui.AppBar
import dev.rollsense.app.core.ui.GhostButton
import dev.rollsense.app.core.ui.IconTile
import dev.rollsense.app.core.ui.Micro
import dev.rollsense.app.core.ui.Pill
import dev.rollsense.app.core.ui.PillTone
import dev.rollsense.app.core.ui.PrimaryButton
import dev.rollsense.app.core.ui.Segmented
import dev.rollsense.app.core.ui.SurfaceCard
import dev.rollsense.app.core.ui.icon
import dev.rollsense.app.core.ui.label
import dev.rollsense.app.core.ui.strokeColor

private enum class ExploreView { MAP, LIST, ROUTES }

private val viewOptions = listOf(
    ExploreView.MAP to "Map",
    ExploreView.LIST to "List",
    ExploreView.ROUTES to "Routes",
)

@Composable
fun ExploreScreen(
    onOpenTechnique: (String) -> Unit,
    viewModel: ExploreViewModel = hiltViewModel(),
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    var view by remember { mutableStateOf(ExploreView.MAP) }

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        AppBar(title = "Explore") {
            Pill(text = "${state.edgeCount} edges", height = 24.dp, fontSize = 9.5.sp)
        }

        Segmented(
            options = viewOptions,
            selected = view,
            onSelect = { next ->
                view = next
                if (next == ExploreView.ROUTES && state.routes.isEmpty()) viewModel.loadRoutes()
            },
            modifier = Modifier.padding(horizontal = 18.dp, vertical = 2.dp),
        )

        when (view) {
            ExploreView.MAP -> MapView(
                state = state,
                onSelect = viewModel::select,
                onReroot = { viewModel.setFocus(state.selected) },
                onShowList = { view = ExploreView.LIST },
            )

            ExploreView.LIST -> ListView(state = state, onOpenTechnique = onOpenTechnique)

            ExploreView.ROUTES -> RoutesView(
                state = state,
                onFrom = viewModel::setFrom,
                onTo = viewModel::setTo,
            )
        }
    }
}

// --- map ---------------------------------------------------------------------

@Composable
private fun MapView(
    state: ExploreUiState,
    onSelect: (String) -> Unit,
    onReroot: () -> Unit,
    onShowList: () -> Unit,
) {
    val ext = MaterialTheme.extended
    Column(Modifier.fillMaxSize()) {
        Legend()

        Box(
            Modifier
                .weight(1f)
                .fillMaxWidth(),
        ) {
            val layout = state.layout
            if (layout != null) {
                GraphCanvas(
                    layout = layout,
                    onNodeClick = { node -> onSelect(node.slug) },
                    modifier = Modifier.fillMaxSize(),
                )
            }
            Text(
                text = "Tap a node to inspect it",
                modifier = Modifier
                    .align(Alignment.TopCenter)
                    .padding(top = 8.dp),
                style = MaterialTheme.typography.labelSmall.copy(
                    fontSize = 9.5.sp,
                    letterSpacing = 0.57.sp,
                ),
                color = ext.text3,
            )
            if (state.loading || layout == null) {
                CircularProgressIndicator(
                    modifier = Modifier
                        .align(Alignment.Center)
                        .size(28.dp),
                    strokeWidth = 2.dp,
                    color = ext.brand,
                )
            }
        }

        FocusSheet(state = state, onReroot = onReroot, onShowList = onShowList)
    }
}

@Composable
private fun Legend() {
    val ext = MaterialTheme.extended
    val legendItems = listOf(
        TransitionType.SUBMISSION to null,
        TransitionType.SWEEP to PathEffect.dashPathEffect(floatArrayOf(5f, 3f)),
        TransitionType.ESCAPE to PathEffect.dashPathEffect(floatArrayOf(7f, 3f, 1.5f, 3f)),
        TransitionType.TRANSITION to null,
    )
    LazyRow(
        contentPadding = PaddingValues(horizontal = 18.dp, vertical = 2.dp),
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        items(legendItems) { item ->
            val type = item.first
            val effect = item.second
            val color = type.strokeColor()
            Row(
                modifier = Modifier
                    .height(26.dp)
                    .clip(RoundedCornerShape(8.dp))
                    .background(ext.surface2)
                    .border(1.dp, ext.line, RoundedCornerShape(8.dp))
                    .padding(horizontal = 9.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                Canvas(Modifier.size(width = 16.dp, height = 2.dp)) {
                    drawLine(
                        color = color,
                        start = Offset(0f, size.height / 2f),
                        end = Offset(size.width, size.height / 2f),
                        strokeWidth = size.height,
                        pathEffect = effect,
                    )
                }
                Text(
                    text = type.label(),
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.sp,
                        letterSpacing = 0.2.sp,
                    ),
                    color = ext.text2,
                )
            }
        }
    }
}

@Composable
private fun FocusSheet(
    state: ExploreUiState,
    onReroot: () -> Unit,
    onShowList: () -> Unit,
) {
    val ext = MaterialTheme.extended
    val outgoing = state.outgoing

    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp))
            .background(MaterialTheme.colorScheme.surface)
            .border(1.dp, ext.line, RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp))
            .padding(start = 16.dp, end = 16.dp, top = 8.dp, bottom = 16.dp),
    ) {
        Box(
            Modifier
                .align(Alignment.CenterHorizontally)
                .width(36.dp)
                .height(4.dp)
                .clip(RoundedCornerShape(3.dp))
                .background(ext.line2),
        )
        Spacer(Modifier.height(12.dp))

        Row(
            Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.Top,
            horizontalArrangement = Arrangement.SpaceBetween,
        ) {
            Column(Modifier.weight(1f)) {
                Micro(state.selectedCategory)
                Spacer(Modifier.height(4.dp))
                Text(
                    text = state.selectedName,
                    style = MaterialTheme.typography.titleMedium,
                    color = ext.text,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            Pill(text = "${outgoing.size} out", tone = PillTone.BRAND, height = 24.dp)
        }

        Spacer(Modifier.height(10.dp))
        Column(verticalArrangement = Arrangement.spacedBy(1.dp)) {
            if (outgoing.isEmpty()) {
                Text(
                    text = "No reviewed transitions leave this position.",
                    style = MaterialTheme.typography.bodySmall,
                    color = ext.text3,
                )
            }
            outgoing.take(3).forEach { edge ->
                Row(
                    Modifier
                        .fillMaxWidth()
                        .padding(vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(9.dp),
                ) {
                    IconTile(
                        icon = edge.type.icon(),
                        tint = edge.type.strokeColor(),
                        size = 26.dp,
                        iconSize = 13.dp,
                        radius = 8.dp,
                    )
                    Text(
                        text = edge.targetName,
                        modifier = Modifier.weight(1f),
                        style = MaterialTheme.typography.bodyMedium.copy(
                            fontSize = 12.5.sp,
                            fontWeight = FontWeight.SemiBold,
                        ),
                        color = ext.text,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = edge.type.label().uppercase(),
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontSize = 9.5.sp,
                            letterSpacing = 0.57.sp,
                        ),
                        color = edge.type.strokeColor(),
                    )
                }
            }
        }

        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            PrimaryButton(
                text = if (state.selected == state.focus) "Re-rooted here" else "Re-root here",
                onClick = onReroot,
                modifier = Modifier.weight(1f),
            )
            GhostButton(text = "List", onClick = onShowList, modifier = Modifier.weight(1f))
        }
    }
}

// --- list --------------------------------------------------------------------

@Composable
private fun ListView(
    state: ExploreUiState,
    onOpenTechnique: (String) -> Unit,
) {
    val ext = MaterialTheme.extended
    // GraphEdge endpoints are node ids, not slugs; resolve once for the rows.
    val nodesById = state.graph?.nodes.orEmpty().associateBy { it.id }
    val reachable = state.layout?.nodes?.count { it.hop > 0 } ?: 0
    LazyColumn(
        contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 10.dp, bottom = 24.dp),
    ) {
        item {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(bottom = 10.dp),
                verticalAlignment = Alignment.Bottom,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Micro("From ${state.focusName}")
                Micro(
                    "$reachable ${if (reachable == 1) "position" else "positions"}",
                    color = ext.brand,
                )
            }
        }

        state.byHop.forEach { (hop, nodes) ->
            if (hop > 1) {
                item(key = "hop-$hop") {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(top = 20.dp, bottom = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Text(
                            text = "$hop hops",
                            style = MaterialTheme.typography.labelMedium.copy(letterSpacing = 1.sp),
                            color = ext.text3,
                        )
                        Box(
                            Modifier
                                .weight(1f)
                                .height(1.dp)
                                .background(ext.line),
                        )
                        Text(
                            text = nodes.size.toString(),
                            style = MaterialTheme.typography.labelSmall.copy(
                                fontSize = 10.5.sp,
                                letterSpacing = 0.sp,
                            ),
                            color = ext.text3,
                        )
                    }
                }
            }
            items(nodes, key = { "n-${it.node.slug}" }) { laidOut ->
                val edge = state.graph?.edges?.firstOrNull {
                    nodesById[it.source]?.slug == state.focus &&
                        nodesById[it.target]?.slug == laidOut.node.slug
                }
                val type = edge?.type
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .clickable { onOpenTechnique(laidOut.node.slug) }
                        .padding(vertical = 11.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(11.dp),
                ) {
                    IconTile(
                        icon = (type ?: TransitionType.TRANSITION).icon(),
                        tint = (type ?: TransitionType.TRANSITION).strokeColor(),
                    )
                    Column(Modifier.weight(1f)) {
                        Text(
                            text = laidOut.node.name,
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
                            text = if (type != null) {
                                "${type.label()} · $hop hop${if (hop > 1) "s" else ""} from ${state.focusName}"
                            } else {
                                "$hop hops · via ${laidOut.node.category.lowercase()}"
                            },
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
}

// --- routes ------------------------------------------------------------------

@Composable
private fun RoutesView(
    state: ExploreUiState,
    onFrom: (String) -> Unit,
    onTo: (String) -> Unit,
) {
    val ext = MaterialTheme.extended

    LazyColumn(
        contentPadding = PaddingValues(start = 18.dp, end = 18.dp, top = 10.dp, bottom = 24.dp),
    ) {
        item {
            Text(
                text = "Pick two positions. RollSense returns every reviewed route, shortest first.",
                style = MaterialTheme.typography.bodyMedium.copy(fontSize = 13.5.sp),
                color = ext.text2,
            )
            Spacer(Modifier.height(14.dp))
        }

        item {
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(9.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                PositionPicker(
                    label = "From",
                    slug = state.fromSlug,
                    positions = state.positions,
                    onSelect = onFrom,
                    modifier = Modifier.weight(1f),
                )
                Box(
                    Modifier
                        .size(42.dp)
                        .clip(RoundedCornerShape(12.dp))
                        .background(ext.brandSoft),
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(
                        Icons.Filled.SwapHoriz,
                        contentDescription = null,
                        tint = ext.brand,
                        modifier = Modifier.size(16.dp),
                    )
                }
                PositionPicker(
                    label = "To",
                    slug = state.toSlug,
                    positions = state.positions,
                    onSelect = onTo,
                    modifier = Modifier.weight(1f),
                )
            }
        }

        item {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(top = 20.dp, bottom = 2.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Micro(
                    if (state.routesLoading) "Searching…" else "${state.routes.size} routes · max 5 hops",
                )
                Micro("Shortest first", color = ext.brand)
            }
        }

        if (state.routesError != null) {
            item {
                Text(
                    text = state.routesError,
                    modifier = Modifier.padding(top = 12.dp),
                    style = MaterialTheme.typography.bodyMedium,
                    color = ext.rose,
                )
            }
        }

        if (!state.routesLoading && state.routesError == null && state.routes.isEmpty()) {
            item {
                Text(
                    text = "No reviewed route connects these two positions yet.",
                    modifier = Modifier.padding(top = 12.dp),
                    style = MaterialTheme.typography.bodyMedium,
                    color = ext.text3,
                )
            }
        }

        items(state.routes) { route ->
            RouteCard(route, state.positions)
        }
    }
}

@Composable
private fun PositionPicker(
    label: String,
    slug: String,
    positions: List<Position>,
    onSelect: (String) -> Unit,
    modifier: Modifier = Modifier,
) {
    val ext = MaterialTheme.extended
    var open by remember { mutableStateOf(false) }
    val name = positions.firstOrNull { it.slug == slug }?.name ?: slug.replace('-', ' ')

    Box(modifier) {
        Column(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(14.dp))
                .background(MaterialTheme.colorScheme.surface)
                .border(1.dp, ext.line, RoundedCornerShape(14.dp))
                .clickable { open = true }
                .padding(horizontal = 12.dp, vertical = 11.dp),
        ) {
            Micro(label, color = ext.text3)
            Spacer(Modifier.height(6.dp))
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(
                    text = name,
                    modifier = Modifier.weight(1f),
                    style = MaterialTheme.typography.titleSmall.copy(
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                    ),
                    color = ext.text,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Icon(
                    Icons.Filled.ExpandMore,
                    contentDescription = null,
                    tint = ext.text3,
                    modifier = Modifier.size(13.dp),
                )
            }
        }

        DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            positions.forEach { position ->
                DropdownMenuItem(
                    text = {
                        Text(
                            text = position.name,
                            style = MaterialTheme.typography.bodyMedium,
                            color = if (position.slug == slug) ext.brand else ext.text,
                        )
                    },
                    onClick = {
                        onSelect(position.slug)
                        open = false
                    },
                )
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun RouteCard(route: Route, positions: List<Position>) {
    val ext = MaterialTheme.extended
    // Routes carry slugs; the design's chain reads as names.
    fun nodeName(slug: String): String =
        positions.firstOrNull { it.slug == slug }?.name ?: slug.replace('-', ' ')
    SurfaceCard(modifier = Modifier.padding(top = 12.dp), radius = 16.dp) {
        Column(Modifier.padding(horizontal = 14.dp, vertical = 13.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = "${route.depth} hops",
                    style = MaterialTheme.typography.titleSmall.copy(
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold,
                    ),
                    color = ext.text,
                )
                Text(
                    text = "~${(route.depth * 20).coerceAtLeast(20)} s read",
                    style = MaterialTheme.typography.labelSmall.copy(
                        fontSize = 10.5.sp,
                        letterSpacing = 0.sp,
                    ),
                    color = ext.text3,
                )
            }
            Spacer(Modifier.height(11.dp))

            // The chain is the route: node, arrow label, node, …
            FlowRow(
                horizontalArrangement = Arrangement.spacedBy(5.dp),
                verticalArrangement = Arrangement.spacedBy(5.dp),
            ) {
                route.steps.forEachIndexed { index, step ->
                    if (index == 0) ChainNode(nodeName(step.from))
                    Text(
                        text = step.type.label().uppercase(),
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontSize = 9.sp,
                            letterSpacing = 0.36.sp,
                        ),
                        color = ext.text3,
                    )
                    ChainNode(nodeName(step.to), end = index == route.steps.lastIndex)
                }
            }
        }
    }
}

@Composable
private fun ChainNode(name: String, end: Boolean = false) {
    val ext = MaterialTheme.extended
    Box(
        Modifier
            .clip(RoundedCornerShape(6.dp))
            .background(if (end) ext.brandSoft else ext.surface2)
            .border(1.dp, if (end) Color.Transparent else ext.line, RoundedCornerShape(6.dp))
            .padding(horizontal = 7.dp, vertical = 4.dp),
    ) {
        Text(
            text = name,
            style = MaterialTheme.typography.labelSmall.copy(
                fontSize = 10.5.sp,
                letterSpacing = 0.sp,
                fontFamily = ManropeFamily,
                fontWeight = FontWeight.Bold,
            ),
            color = if (end) ext.brand else ext.text2,
        )
    }
}
