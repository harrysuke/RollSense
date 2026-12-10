package dev.rollsense.app.feature.technique

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.data.ProgressRepository
import dev.rollsense.app.core.data.RecentStore
import dev.rollsense.app.core.model.ApiError
import dev.rollsense.app.core.model.Belt
import dev.rollsense.app.core.model.LearningState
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
    private val recentStore: RecentStore,
    private val progressRepository: ProgressRepository,
    savedStateHandle: SavedStateHandle,
) : ViewModel() {

    private val slug: String = checkNotNull(savedStateHandle["slug"])

    private val refreshing = MutableStateFlow(false)
    private val lastError = MutableStateFlow<ApiError?>(null)

    /**
     * The belt as the server last reported it, captured when the technique is
     * marked so a later rule-set correction cannot move the history.
     */
    @Volatile
    private var currentBelt: Belt = Belt.UNKNOWN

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

    /** The learner's state for this technique. Local, instant, reversible. */
    val learningState: StateFlow<LearningState> = progressRepository.observeState(slug)
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = LearningState.NEW,
        )

    init {
        // Home offers the last opened record back as "pick up where you left
        // off". Recording it from the *observed* technique rather than from a
        // successful refresh means the card still updates for a learner in a
        // basement with no signal (review finding F9).
        viewModelScope.launch {
            repository.observeTechnique(slug).collect { technique ->
                if (technique == null) return@collect
                currentBelt = technique.beltCategory
                recentStore.record(technique.slug, technique.name)
            }
        }
        refresh()
    }

    /**
     * Sets the learner's state for this technique.
     *
     * The write is local and immediate — no network round trip, because there
     * is no server to write to (principle G1). Marking must work in a basement.
     */
    fun mark(state: LearningState) {
        viewModelScope.launch {
            progressRepository.setState(slug, state, currentBelt)
        }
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
