package dev.rollsense.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.Image
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.painterResource
import androidx.core.view.WindowCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.lifecycleScope
import dagger.hilt.android.AndroidEntryPoint
import dev.rollsense.app.core.data.CatalogueSync
import dev.rollsense.app.core.data.ThemeStore
import dev.rollsense.app.core.designsystem.LocalThemeController
import dev.rollsense.app.core.designsystem.RollSenseTheme
import dev.rollsense.app.core.designsystem.ThemeController
import dev.rollsense.app.core.designsystem.ThemeMode
import dev.rollsense.app.navigation.RollSenseNavHost
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import javax.inject.Inject

private const val SPLASH_HOLD_MS = 850L

@AndroidEntryPoint
class MainActivity : ComponentActivity() {

    @Inject
    lateinit var themeStore: ThemeStore

    @Inject
    lateinit var catalogueSync: CatalogueSync

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        // enableEdgeToEdge clears the window background. The launch artwork is
        // the window background too, so there is no blank frame before Compose.
        window.setBackgroundDrawableResource(R.drawable.splash_background)
        // The catalogue is the offline library, so it has to be on the device
        // before anyone asks for it. Refreshing on launch is what makes
        // "works offline" true on a fresh install — previously the refresh
        // only fired from the search screen, so a cold start showed an empty
        // library until the user happened to open search.
        lifecycleScope.launch { catalogueSync.syncIfStale() }
        setContent {
            val mode by themeStore.mode.collectAsStateWithLifecycle(
                initialValue = ThemeMode.AUTO,
            )
            val systemDark = isSystemInDarkTheme()
            val darkTheme = when (mode) {
                ThemeMode.AUTO -> systemDark
                ThemeMode.LIGHT -> false
                ThemeMode.DARK -> true
            }
            // Hold the same artwork Compose draws over the app. Doing this
            // inside MainActivity avoids a second window and the black gap a
            // separate splash activity produces on Android 12+.
            var showSplash by remember { mutableStateOf(true) }
            LaunchedEffect(Unit) {
                delay(SPLASH_HOLD_MS)
                showSplash = false
            }
            // Edge-to-edge leaves the status/navigation icons to us; without
            // this, light screens get white-on-white glyphs.
            LaunchedEffect(darkTheme) {
                val insets = WindowCompat.getInsetsController(window, window.decorView)
                insets?.isAppearanceLightStatusBars = !darkTheme
                insets?.isAppearanceLightNavigationBars = !darkTheme
            }
            val controller = remember(mode) {
                ThemeController(mode) { next ->
                    lifecycleScope.launch { themeStore.setMode(next) }
                }
            }

            CompositionLocalProvider(LocalThemeController provides controller) {
                RollSenseTheme(darkTheme = darkTheme) {
                    Box(modifier = Modifier.fillMaxSize()) {
                        Surface(
                            modifier = Modifier.fillMaxSize(),
                            color = MaterialTheme.colorScheme.background,
                        ) {
                            RollSenseNavHost()
                        }
                        if (showSplash) {
                            Image(
                                painter = painterResource(R.drawable.splash_full),
                                contentDescription = null,
                                modifier = Modifier.fillMaxSize(),
                                contentScale = ContentScale.FillBounds,
                            )
                        }
                    }
                }
            }
        }
    }
}
