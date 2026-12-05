package dev.rollsense.app.feature.technique

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.model.ApiError
import dev.rollsense.app.core.model.Technique
import dev.rollsense.app.core.network.ApiException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface TechniqueUiState {
    data object Loading : TechniqueUiState

    /** Full record. [offline] means the refresh failed but a cached copy exists. */
    data class Ready(
        val technique: Technique,
        val refreshing: Boolean,
        val offline: Boolean,
    ) : TechniqueUiState

    /** Only the catalogue row is cached; detail sections need one connection. */
    data class Partial(val technique: Technique, val refreshing: Boolean) : TechniqueUiState

    data class Failed(val error: ApiError) : TechniqueUiState
}

@HiltViewModel
class TechniqueViewModel @Inject constructor(
    private val repository: CatalogueRepository,
    savedStateHandle: SavedStateHandle,
) : ViewModel() {

    private val slug: String = checkNotNull(savedStateHandle["slug"])

    private val refreshing = MutableStateFlow(false)
    private val lastError = MutableStateFlow<ApiError?>(null)

    val state: StateFlow<TechniqueUiState> =
        combine(repository.observeTechnique(slug), refreshing, lastError) { technique, isRefreshing, error ->
            when {
                technique == null && error != null -> TechniqueUiState.Failed(error)
                technique == null -> TechniqueUiState.Loading
                technique.steps.isEmpty() && technique.descriptionMd.isBlank() ->
                    TechniqueUiState.Partial(technique, isRefreshing)
                else -> TechniqueUiState.Ready(technique, isRefreshing, offline = error != null)
            }
        }.stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = TechniqueUiState.Loading,
        )

    init {
        refresh()
    }

    fun refresh() {
        viewModelScope.launch {
            refreshing.value = true
            val result = repository.refreshTechnique(slug)
            val failure = result.exceptionOrNull()
            lastError.value = failure?.let { error ->
                (error as? ApiException)?.error ?: ApiError.Unknown(error)
            }

            // A delisted technique (status != CANONICAL) returns 404. Drop the
            // cached row so it stops appearing in offline lists.
            if ((lastError.value as? ApiError.Http)?.status == 404) {
                repository.deleteTechnique(slug)
            }
            refreshing.value = false
        }
    }
}
