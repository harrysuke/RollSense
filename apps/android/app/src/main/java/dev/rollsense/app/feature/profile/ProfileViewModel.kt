package dev.rollsense.app.feature.profile

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.AuthRepository
import dev.rollsense.app.core.data.CatalogueRepository
import dev.rollsense.app.core.data.ProgressRepository
import dev.rollsense.app.core.data.Session
import dev.rollsense.app.core.model.ProgressSnapshot
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class ProfileUiState(
    val techniques: Int = 0,
    val cached: Int = 0,
    val positions: Int = 0,
    val session: Session? = null,
    val progress: ProgressSnapshot = ProgressSnapshot(),
)

@HiltViewModel
class ProfileViewModel @Inject constructor(
    repository: CatalogueRepository,
    private val authRepository: AuthRepository,
    progressRepository: ProgressRepository,
) : ViewModel() {

    private val _state = MutableStateFlow(ProfileUiState())
    val state: StateFlow<ProfileUiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            repository.observeCatalogue().collect { rows ->
                _state.update { it.copy(techniques = rows.size) }
            }
        }
        viewModelScope.launch {
            repository.observeDetailedCount().collect { cached ->
                _state.update { it.copy(cached = cached) }
            }
        }
        viewModelScope.launch {
            repository.observePositions().collect { positions ->
                _state.update { it.copy(positions = positions.size) }
            }
        }
        viewModelScope.launch {
            authRepository.session.collect { session ->
                _state.update { it.copy(session = session) }
            }
        }
        viewModelScope.launch {
            progressRepository.snapshot.collect { snapshot ->
                _state.update { it.copy(progress = snapshot) }
            }
        }
    }

    fun signOut() {
        viewModelScope.launch { authRepository.signOut() }
    }
}
