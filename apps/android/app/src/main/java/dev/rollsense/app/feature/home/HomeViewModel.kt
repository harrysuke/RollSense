package dev.rollsense.app.feature.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.AuthRepository
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.data.ProgressRepository
import dev.rollsense.app.core.data.RecentStore
import dev.rollsense.app.core.data.RecentTechnique
import dev.rollsense.app.core.data.Session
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
    val session: Session? = null,
) {
    val coverage: Float
        get() = if (total == 0) 0f else detailed.toFloat() / total

    /** Busiest positions first — those are the ones worth a tile. */
    val startTiles: List<Position>
        get() = positions.sortedByDescending { it.outgoing }.take(6)

    /**
     * What to call the signed-in learner, or null when nobody is signed in.
     *
     * Only the first word of the display name: the greeting is one 29sp
     * ExtraBold line, and Google hands back names like "Khairy Benjury
     * Elmalizi (樹里浬)" which would wrap to three lines and swamp the screen.
     * The first token is the given name in every format seen so far.
     *
     * When the account carries no name at all, the email's local part is the
     * honest fallback — it is what the person actually signed in with, rather
     * than a name this app invented.
     */
    val greetingName: String?
        get() {
            val user = session?.user ?: return null
            val given = user.displayName.trim().substringBefore(' ').trim()
            if (given.isNotEmpty()) return given
            return user.email.substringBefore('@').trim().takeIf { it.isNotEmpty() }
        }
}

@HiltViewModel
class HomeViewModel @Inject constructor(
    repository: CatalogueRepository,
    recentStore: RecentStore,
    progressRepository: ProgressRepository,
    authRepository: AuthRepository,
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
        viewModelScope.launch {
            authRepository.session.collect { session ->
                _state.update { it.copy(session = session) }
            }
        }
    }
}
