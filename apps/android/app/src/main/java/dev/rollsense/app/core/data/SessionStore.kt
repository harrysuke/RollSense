package dev.rollsense.app.core.data

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject
import javax.inject.Singleton

private val Context.sessionDataStore by preferencesDataStore(name = "session")

data class SessionUser(
    val id: String,
    val email: String,
    val displayName: String,
    val role: String,
)

data class Session(
    val accessToken: String,
    val user: SessionUser,
)

/**
 * Device-local bearer session.
 *
 * The API returns the same signed payload it uses for its web cookie, but the
 * Android client sends it as `Authorization: Bearer` so it does not need a
 * persistent cookie jar. Tokens are kept in DataStore (sandboxed to the app);
 * refresh/revocation belongs to the server-side bearer work in §10 of the
 * solution doc.
 */
@Singleton
class SessionStore @Inject constructor(
    @ApplicationContext private val context: Context,
) {
    val session: Flow<Session?> = context.sessionDataStore.data.map { prefs ->
        val token = prefs[TOKEN] ?: return@map null
        Session(
            accessToken = token,
            user = SessionUser(
                id = prefs[USER_ID].orEmpty(),
                email = prefs[EMAIL].orEmpty(),
                displayName = prefs[DISPLAY_NAME].orEmpty(),
                role = prefs[ROLE].orEmpty(),
            ),
        )
    }

    suspend fun save(session: Session) {
        context.sessionDataStore.edit { prefs ->
            prefs[TOKEN] = session.accessToken
            prefs[USER_ID] = session.user.id
            prefs[EMAIL] = session.user.email
            prefs[DISPLAY_NAME] = session.user.displayName
            prefs[ROLE] = session.user.role
        }
    }

    suspend fun clear() {
        context.sessionDataStore.edit { prefs ->
            prefs.remove(TOKEN)
            prefs.remove(USER_ID)
            prefs.remove(EMAIL)
            prefs.remove(DISPLAY_NAME)
            prefs.remove(ROLE)
        }
    }

    private companion object {
        val TOKEN = stringPreferencesKey("access_token")
        val USER_ID = stringPreferencesKey("user_id")
        val EMAIL = stringPreferencesKey("email")
        val DISPLAY_NAME = stringPreferencesKey("display_name")
        val ROLE = stringPreferencesKey("role")
    }
}
