package dev.rollsense.app.feature.search

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.data.SearchSource
import dev.rollsense.app.core.model.ApiError
import dev.rollsense.app.core.model.SearchHit
import dev.rollsense.app.core.model.TechniqueStub
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed interface SearchUiState {
    data object Idle : SearchUiState
    data object Loading : SearchUiState
    data class Results(
        val hits: List<SearchHit>,
        val source: SearchSource,
        /** Query and aliases of the best match — the design's "Searched as" row. */
        val aliases: List<String> = emptyList(),
    ) : SearchUiState
    data class Empty(val query: String) : SearchUiState
    data class Failed(val error: ApiError) : SearchUiState
}

@HiltViewModel
class SearchViewModel @Inject constructor(
    private val repository: CatalogueRepository,
) : ViewModel() {

    private val _query = MutableStateFlow("")
    val query: StateFlow<String> = _query.asStateFlow()

    private val _state = MutableStateFlow<SearchUiState>(SearchUiState.Idle)
    val state: StateFlow<SearchUiState> = _state.asStateFlow()

    private val _catalogue = MutableStateFlow<List<TechniqueStub>>(emptyList())
    val catalogue: StateFlow<List<TechniqueStub>> = _catalogue.asStateFlow()

    private var searchJob: Job? = null

    init {
        viewModelScope.launch {
            repository.observeCatalogue().collect { _catalogue.value = it }
        }
        // The catalogue refresh is started once per app launch, from
        // MainActivity, so the library is populated whichever tab is opened
        // first. Failures are silent there: an offline first launch is a
        // supported state, not an error.
    }

    fun onQueryChange(value: String, immediate: Boolean = false) {
        _query.value = value
        searchJob?.cancel()

        if (value.isBlank()) {
            _state.value = SearchUiState.Idle
            return
        }

        searchJob = viewModelScope.launch {
            // Debounce keystrokes; a retry after a failure must not wait.
            if (!immediate) delay(250)
            _state.value = SearchUiState.Loading
            val outcome = repository.search(value)
            _state.value = if (outcome.hits.isEmpty()) {
                SearchUiState.Empty(value.trim())
            } else {
                // FTS only returns one matched_alias per hit, which can be an
                // unrelated synonym from a lower-ranked row. The design wants
                // the aliases that explain the query, so read them from the
                // best-match detail and fall back to the query when offline.
                val best = outcome.hits.first()
                val detailAliases = repository.refreshTechnique(best.slug)
                    .getOrNull()
                    ?.aliases
                    ?.map { it.text }
                    .orEmpty()
                SearchUiState.Results(
                    hits = outcome.hits,
                    source = outcome.source,
                    aliases = (listOf(best.name) + detailAliases)
                        .filter { it.isNotBlank() }
                        .distinct()
                        .take(4),
                )
            }
        }
    }

    fun clear() {
        searchJob?.cancel()
        _query.value = ""
        _state.value = SearchUiState.Idle
    }
}
