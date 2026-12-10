package dev.rollsense.app.feature.explore

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.model.ApiError
import dev.rollsense.app.core.model.Graph
import dev.rollsense.app.core.model.Position
import dev.rollsense.app.core.model.Route
import dev.rollsense.app.core.model.TransitionType
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

/** One transition leaving the selected node, resolved to display names. */
data class OutgoingEdge(
    val targetSlug: String,
    val targetName: String,
    val type: TransitionType,
)

data class ExploreUiState(
    val positions: List<Position> = emptyList(),
    /** Root of the graph. */
    val focus: String = "",
    /** Node whose sheet is open; follows [focus] until the user taps another. */
    val selected: String = "",
    val graph: Graph? = null,
    val layout: GraphLayout? = null,
    val fromSlug: String = "",
    val toSlug: String = "",
    val routes: List<Route> = emptyList(),
    val routesLoading: Boolean = false,
    val routesError: String? = null,
    val loading: Boolean = false,
    val error: ApiError? = null,
) {
    val edgeCount: Int get() = graph?.edges?.size ?: 0

    private fun nodeName(slug: String): String =
        graph?.nodes?.firstOrNull { it.slug == slug }?.name
            ?: positions.firstOrNull { it.slug == slug }?.name
            ?: slug.replace('-', ' ')

    private fun nodeCategory(slug: String): String =
        graph?.nodes?.firstOrNull { it.slug == slug }?.category
            ?: positions.firstOrNull { it.slug == slug }?.category
            ?: "Position"

    val selectedName: String get() = nodeName(selected)
    val selectedCategory: String get() = nodeCategory(selected)
    val focusName: String get() = nodeName(focus)

    val outgoing: List<OutgoingEdge>
        get() = graph?.edges
            // GraphEdge endpoints are node ids (e.g. "pos-closed-guard"), while
            // focus/selected are slugs. Resolve both ends before comparing or
            // the focus sheet reports zero transitions for every position.
            ?.filter { edge ->
                val source = graph.nodes.firstOrNull { it.id == edge.source }?.slug
                    ?: edge.source
                source == selected
            }
            ?.map { edge ->
                val target = graph.nodes.firstOrNull { it.id == edge.target }?.slug
                    ?: edge.target
                OutgoingEdge(target, nodeName(target), edge.type)
            }
            ?.distinctBy { it.targetSlug to it.type }
            ?.sortedBy { it.type.ordinal }
            ?: emptyList()

    /** Nodes grouped by hop distance, for the List view. */
    val byHop: List<Pair<Int, List<LaidOutNode>>>
        get() = layout?.nodes
            ?.groupBy { it.hop }
            ?.toSortedMap()
            ?.map { (hop, nodes) -> hop to nodes.sortedBy { it.node.name } }
            ?: emptyList()
}

@HiltViewModel
class ExploreViewModel @Inject constructor(
    private val repository: CatalogueRepository,
) : ViewModel() {

    private val _state = MutableStateFlow(ExploreUiState())
    val state: StateFlow<ExploreUiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            repository.observePositions().collect { positions ->
                _state.update { current ->
                    if (current.focus.isNotBlank()) {
                        current.copy(positions = positions)
                    } else {
                        // First load: root at a familiar guard and pre-seed the
                        // route pickers with two distinct positions.
                        val focus = positions.firstOrNull { it.slug == "closed-guard" }?.slug
                            ?: positions.firstOrNull()?.slug
                            ?: return@update current
                        val from = positions.firstOrNull { it.slug == "side-control" }?.slug ?: focus
                        val to = positions.firstOrNull { it.slug == "back-control" }?.slug
                            ?: positions.firstOrNull { it.slug != from }?.slug
                            ?: from
                        current.copy(
                            positions = positions,
                            focus = focus,
                            selected = focus,
                            fromSlug = from,
                            toSlug = to,
                        )
                    }
                }
                if (_state.value.graph == null && _state.value.focus.isNotBlank()) {
                    loadGraph()
                }
            }
        }
    }

    fun select(slug: String) {
        _state.update { it.copy(selected = slug) }
    }

    fun setFocus(slug: String) {
        if (slug == _state.value.focus) return
        _state.update { it.copy(focus = slug, selected = slug) }
        loadGraph()
    }

    fun setFrom(slug: String) {
        _state.update { it.copy(fromSlug = slug) }
        loadRoutes()
    }

    fun setTo(slug: String) {
        _state.update { it.copy(toSlug = slug) }
        loadRoutes()
    }

    fun loadGraph() {
        val current = _state.value
        if (current.focus.isBlank()) return
        viewModelScope.launch {
            _state.update { it.copy(loading = true, error = null) }
            repository.graph(current.focus, depth = 2)
                .onSuccess { graph ->
                    val layout = RingLayout.layout(graph, current.focus, maxHops = 2)
                    _state.update { it.copy(graph = graph, layout = layout, loading = false) }
                }
                .onFailure { throwable ->
                    _state.update { it.copy(loading = false, error = ApiError.Unknown(throwable)) }
                }
        }
    }

    fun loadRoutes() {
        val current = _state.value
        if (current.fromSlug.isBlank() || current.toSlug.isBlank()) return
        viewModelScope.launch {
            _state.update { it.copy(routesLoading = true, routesError = null) }
            repository.paths(current.fromSlug, current.toSlug, maxHops = 5)
                .onSuccess { routes ->
                    _state.update { it.copy(routes = routes, routesLoading = false) }
                }
                .onFailure { throwable ->
                    val error = (throwable as? dev.rollsense.app.core.network.ApiException)?.error
                    _state.update {
                        it.copy(
                            routesLoading = false,
                            routes = emptyList(),
                            routesError = error?.message ?: "Could not load routes",
                        )
                    }
                }
        }
    }
}
