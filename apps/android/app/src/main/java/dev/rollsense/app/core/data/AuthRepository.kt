package dev.rollsense.app.core.data

import dev.rollsense.app.core.model.ApiError
import dev.rollsense.app.core.network.GoogleLoginRequestDto
import dev.rollsense.app.core.network.RollSenseApi
import dev.rollsense.app.core.network.apiCall
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.firstOrNull
import javax.inject.Inject
import javax.inject.Singleton

/** Bridges the Credential Manager ID token to a RollSense bearer session. */
@Singleton
class AuthRepository @Inject constructor(
    private val api: RollSenseApi,
    private val sessionStore: SessionStore,
) {
    val session: Flow<Session?> = sessionStore.session

    suspend fun signInWithGoogle(idToken: String): Result<Session> {
        val outcome = apiCall { api.googleLogin(GoogleLoginRequestDto(idToken)) }
        val response = outcome.getOrElse { return Result.failure(it) }
        if (response.tokenType.equals("Bearer", ignoreCase = true).not()) {
            return Result.failure(
                dev.rollsense.app.core.network.ApiException(
                    ApiError.Unknown(IllegalStateException("Unsupported token type: ${response.tokenType}"))
                ),
            )
        }
        val session = Session(
            accessToken = response.accessToken,
            user = SessionUser(
                id = response.user.id,
                email = response.user.email,
                displayName = response.user.displayName,
                role = response.user.role,
            ),
        )
        sessionStore.save(session)
        return Result.success(session)
    }

    suspend fun signOut() {
        // The API deny-lists whatever token the caller presents. Send the token
        // explicitly rather than relying on the interceptor, and call this before
        // clearing local state so the request still carries it.
        val token = sessionStore.session.firstOrNull()?.accessToken
        runCatching {
            apiCall { api.logout(token?.let { "Bearer $it" }) }
        }
        sessionStore.clear()
    }
}
