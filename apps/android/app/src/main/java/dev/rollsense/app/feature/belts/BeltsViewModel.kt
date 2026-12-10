package dev.rollsense.app.feature.belts

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.data.ProgressRepository
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.ProgressSnapshot
import dev.rollsense.app.core.model.TechniqueStub
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class BeltsUiState(
    val total: Int = 0,
    val cached: Int = 0,
    val byBelt: Map<Belt, Int> = emptyMap(),
    val uncached: List<TechniqueStub> = emptyList(),
    val loaded: Boolean = false,
    val progress: ProgressSnapshot = ProgressSnapshot(),
) {
    val coverage: Float get() = if (total == 0) 0f else cached.toFloat() / total
    val beltCount: Int get() = byBelt.count { it.value > 0 }
}

@HiltViewModel
class BeltsViewModel @Inject constructor(
    repository: CatalogueRepository,
    progressRepository: ProgressRepository,
) : ViewModel() {

    private val _state = MutableStateFlow(BeltsUiState())
    val state: StateFlow<BeltsUiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            repository.observeCatalogue().collect { rows ->
                _state.update {
                    it.copy(
                        total = rows.size,
                        byBelt = rows.groupingBy { stub -> stub.beltCategory }.eachCount(),
                        loaded = true,
                    )
                }
            }
        }
        viewModelScope.launch {
            repository.observeDetailedCount().collect { cached ->
                _state.update { it.copy(cached = cached) }
            }
        }
        viewModelScope.launch {
            repository.observeUncached(limit = 3).collect { rows ->
                _state.update { it.copy(uncached = rows) }
            }
        }
        viewModelScope.launch {
            progressRepository.snapshot.collect { snapshot ->
                _state.update { it.copy(progress = snapshot) }
            }
        }
    }
}
