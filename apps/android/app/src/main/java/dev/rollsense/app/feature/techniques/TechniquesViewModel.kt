package dev.rollsense.app.feature.techniques

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.Difficulty
import dev.rollsense.app.core.model.TechniqueStub
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class TechniquesUiState(
    val all: List<TechniqueStub> = emptyList(),
    val difficulty: Difficulty? = null,
    val belt: Belt? = null,
    val loaded: Boolean = false,
) {
    val filtered: List<TechniqueStub>
        get() = all.filter { stub ->
            (difficulty == null || stub.difficulty == difficulty) &&
                (belt == null || stub.beltCategory == belt)
        }

    /**
     * Groups in belt order, skipping empties. The catalogue's own taxonomy is
     * belt category; the list payload carries no position, so grouping by
     * position would mean an N+1 fetch per row.
     */
    val groups: List<Pair<Belt, List<TechniqueStub>>>
        get() {
            val order = listOf(Belt.WHITE, Belt.BLUE, Belt.PURPLE, Belt.BROWN, Belt.BLACK, Belt.RED, Belt.UNKNOWN)
            val byBelt = filtered.groupBy { it.beltCategory }
            return order.mapNotNull { belt ->
                val rows = byBelt[belt]?.sortedBy { it.name }
                if (rows.isNullOrEmpty()) null else belt to rows
            }
        }
}

@HiltViewModel
class TechniquesViewModel @Inject constructor(
    repository: CatalogueRepository,
) : ViewModel() {

    private val _state = MutableStateFlow(TechniquesUiState())
    val state: StateFlow<TechniquesUiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            repository.observeCatalogue().collect { rows ->
                _state.update { it.copy(all = rows, loaded = true) }
            }
        }
    }

    fun setDifficulty(difficulty: Difficulty?) {
        _state.update { it.copy(difficulty = difficulty) }
    }

    fun setBelt(belt: Belt?) {
        _state.update { it.copy(belt = belt) }
    }
}
