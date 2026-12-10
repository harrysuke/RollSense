package dev.rollsense.app.feature.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.data.ProgressRepository
import dev.rollsense.app.core.data.RecentStore
import dev.rollsense.app.core.data.RecentTechnique
import dev.rollsense.app.core.model.Position
import dev.rollsense.app.core.model.ProgressSnapshot
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class HomeUiState(
    val total: Int = 0,
    val detailed: Int = 0,
    val positions: List<Position> = emptyList(),
    val recent: RecentTechnique? = null,
    val loaded: Boolean = false,
    val progress: ProgressSnapshot = ProgressSnapshot(),
) {
    val coverage: Float
        get() = if (total == 0) 0f else detailed.toFloat() / total

    /** Busiest positions first — those are the ones worth a tile. */
    val startTiles: List<Position>
        get() = positions.sortedByDescending { it.outgoing }.take(6)
}

@HiltViewModel
class HomeViewModel @Inject constructor(
    repository: CatalogueRepository,
    recentStore: RecentStore,
    progressRepository: ProgressRepository,
) : ViewModel() {

    private val _state = MutableStateFlow(HomeUiState())
    val state: StateFlow<HomeUiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            repository.observeCatalogue().collect { rows ->
                _state.update { it.copy(total = rows.size, loaded = true) }
            }
        }
        viewModelScope.launch {
            repository.observeDetailedCount().collect { cached ->
                _state.update { it.copy(detailed = cached) }
            }
        }
        viewModelScope.launch {
            repository.observePositions().collect { positions ->
                _state.update { it.copy(positions = positions) }
            }
        }
        viewModelScope.launch {
            recentStore.last.collect { recent ->
                _state.update { it.copy(recent = recent) }
            }
        }
        viewModelScope.launch {
            progressRepository.snapshot.collect { snapshot ->
                _state.update { it.copy(progress = snapshot) }
            }
        }
    }
}
