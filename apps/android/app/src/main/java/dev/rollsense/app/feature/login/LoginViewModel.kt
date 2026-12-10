package dev.rollsense.app.feature.login

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import dev.rollsense.app.core.data.AuthRepository
import dev.rollsense.app.core.network.ApiException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class LoginUiState(
    val busy: Boolean = false,
    val error: String? = null,
)

@HiltViewModel
class LoginViewModel @Inject constructor(
    private val authRepository: AuthRepository,
) : ViewModel() {

    private val _state = MutableStateFlow(LoginUiState())
    val state: StateFlow<LoginUiState> = _state.asStateFlow()

    fun signIn(idToken: String, onSuccess: () -> Unit) {
        if (_state.value.busy) return
        _state.update { it.copy(busy = true, error = null) }
        viewModelScope.launch {
            authRepository.signInWithGoogle(idToken)
                .onSuccess { onSuccess() }
                .onFailure { throwable ->
                    val message = (throwable as? ApiException)?.error?.message
                        ?: throwable.message
                        ?: "Could not sign in"
                    _state.update { it.copy(busy = false, error = message) }
                }
        }
    }

    fun credentialError(message: String) {
        _state.update { it.copy(busy = false, error = message) }
    }

    fun clearError() {
        _state.update { it.copy(error = null) }
    }
}
