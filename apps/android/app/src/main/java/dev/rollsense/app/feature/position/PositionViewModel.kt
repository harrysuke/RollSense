package dev.rollsense.app.feature.position

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.model.Position
import dev.rollsense.app.core.model.TransitionType
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.map
import javax.inject.Inject

data class PositionUiState(
    val position: Position? = null,
    val leaving: List<LeavingTechnique> = emptyList(),
    val loaded: Boolean = false,
)

/**
 * One technique reachable from this position.
 *
 * [type] is parsed tolerantly here rather than in the composable, so an
 * unknown server value degrades to `UNKNOWN` once instead of on every
 * recomposition.
 */
data class LeavingTechnique(
    val slug: String,
    val name: String,
    val type: TransitionType,
)

/**
 * One position on the graph.
 *
 * Positions are the **nodes** of the knowledge graph and techniques are the
 * typed edges, so the position screen answers a different question from the
 * technique screen: not "how do I do this move?" but "what can I do from
 * here?". That is why transitions land here rather than back at another
 * technique (review finding F1).
 */
@HiltViewModel
class PositionViewModel @Inject constructor(
    private val repository: CatalogueRepository,
    savedStateHandle: SavedStateHandle,
) : ViewModel() {

    private val slug: String = checkNotNull(savedStateHandle["slug"])

    private val leaving = MutableStateFlow<List<LeavingTechnique>>(emptyList())

    val state: StateFlow<PositionUiState> =
        combine(repository.observePosition(slug), leaving) { position, leaving ->
            PositionUiState(
                position = position,
                leaving = leaving,
                loaded = position != null,
            )
        }.stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = PositionUiState(),
        )

    init {
        // The reachable techniques come from cached transitions. A device with
        // no signal gets whatever has been fetched; the screen says so rather
        // than implying the list is complete.
        viewModelScope.launch {
            leaving.value = repository.transitionsFrom(slug).map { link ->
                LeavingTechnique(
                    slug = link.slug,
                    name = link.name,
                    type = TransitionType.parse(link.relation),
                )
            }
        }
    }
}
