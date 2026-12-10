package dev.rollsense.app.core.data

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.longPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import dagger.hilt.android.qualifiers.ApplicationContext
import dev.rollsense.app.core.designsystem.ThemeMode
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject
import javax.inject.Singleton

private val Context.recentDataStore by preferencesDataStore(name = "recent")
private val Context.themeDataStore by preferencesDataStore(name = "theme")

/** The last technique the user opened, so Home can offer it back. */
data class RecentTechnique(
    val slug: String,
    val name: String,
    val openedAt: Long,
)

/**
 * Tiny, device-local session memory.
 *
 * The API has no per-user progress endpoint yet (`docs/mobile/android-solution.md`
 * §9.2), so "resume" cannot mean step position. It means the last record you
 * looked at — which is what a practitioner actually wants when they reopen the
 * app between rounds, and it needs no account.
 */
@Singleton
class RecentStore @Inject constructor(
    @ApplicationContext private val context: Context,
) {

    val last: Flow<RecentTechnique?> = context.recentDataStore.data.map { prefs ->
        val slug = prefs[SLUG] ?: return@map null
        RecentTechnique(
            slug = slug,
            name = prefs[NAME].orEmpty(),
            openedAt = prefs[OPENED_AT] ?: 0L,
        )
    }

    suspend fun record(slug: String, name: String) {
        context.recentDataStore.edit { prefs ->
            prefs[SLUG] = slug
            prefs[NAME] = name
            prefs[OPENED_AT] = System.currentTimeMillis()
        }
    }

    private companion object {
        val SLUG = stringPreferencesKey("last_slug")
        val NAME = stringPreferencesKey("last_name")
        val OPENED_AT = longPreferencesKey("last_opened_at")
    }
}

/** The chosen appearance mode, persisted locally like every other preference. */
@Singleton
class ThemeStore @Inject constructor(
    @ApplicationContext private val context: Context,
) {
    val mode: Flow<ThemeMode> = context.themeDataStore.data.map { prefs ->
        runCatching {
            ThemeMode.valueOf(prefs[THEME_MODE] ?: ThemeMode.AUTO.name)
        }.getOrDefault(ThemeMode.AUTO)
    }

    suspend fun setMode(mode: ThemeMode) {
        context.themeDataStore.edit { prefs ->
            prefs[THEME_MODE] = mode.name
        }
    }

    private companion object {
        val THEME_MODE = stringPreferencesKey("theme_mode")
    }
}
