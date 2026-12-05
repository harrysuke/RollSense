package dev.rollsense.app.feature.explore

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.model.ApiError
import dev.rollsense.app.core.model.Position
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class ExploreUiState(
    val positions: List<Position> = emptyList(),
    val focus: String = "closed-guard",
    val depth: Int = 2,
    val layout: GraphLayout? = null,
    val loading: Boolean = false,
    val error: ApiError? = null,
)

@HiltViewModel
class ExploreViewModel @Inject constructor(
    private val repository: CatalogueRepository,
) : ViewModel() {

    private val _state = MutableStateFlow(ExploreUiState())
    val state: StateFlow<ExploreUiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            repository.observePositions().collect { positions ->
                _state.update { it.copy(positions = positions) }
            }
        }
        loadGraph()
    }

    fun setFocus(slug: String) {
        if (slug == _state.value.focus) return
        _state.update { it.copy(focus = slug) }
        loadGraph()
    }

    fun setDepth(depth: Int) {
        if (depth == _state.value.depth) return
        _state.update { it.copy(depth = depth) }
        loadGraph()
    }

    fun loadGraph() {
        val current = _state.value
        viewModelScope.launch {
            _state.update { it.copy(loading = true, error = null) }
            val result = repository.graph(current.focus, current.depth)
            result.onSuccess { graph ->
                val layout = RingLayout.layout(graph, current.focus, maxHops = current.depth)
                _state.update { it.copy(layout = layout, loading = false) }
            }.onFailure { throwable ->
                _state.update {
                    it.copy(
                        loading = false,
                        error = ApiError.Unknown(throwable),
                    )
                }
            }
        }
    }
}
