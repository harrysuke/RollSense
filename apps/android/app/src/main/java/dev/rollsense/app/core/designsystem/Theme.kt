package dev.rollsense.app.core.designsystem

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color

/**
 * Colours Material 3 has no slot for. `cta` exists because the web app keeps
 * solid call-to-action buttons on indigo-600 in both themes — the dark theme
 * lightens `primary` for text contrast, and a filled button inheriting that
 * light indigo would stop reading as the brand.
 */
@Immutable
data class ExtendedColors(
    val cta: Color,
    val onCta: Color,
    val legal: Color,
    val restricted: Color,
    val illegal: Color,
    val stale: Color,
)

private val LightExtended = ExtendedColors(
    cta = Brand600,
    onCta = Color.White,
    legal = Emerald700,
    restricted = Amber700,
    illegal = Rose700,
    stale = Amber700,
)

private val DarkExtended = ExtendedColors(
    cta = Brand600,
    onCta = Color.White,
    legal = Color(0xFF6EE7B7),
    restricted = Color(0xFFFCD34D),
    illegal = Color(0xFFFDA4AF),
    stale = Color(0xFFFCD34D),
)

val LocalExtendedColors = staticCompositionLocalOf { LightExtended }

private val LightScheme = lightColorScheme(
    primary = Brand600,
    onPrimary = Color.White,
    primaryContainer = Brand50,
    onPrimaryContainer = Brand900,
    secondary = Emerald500,
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFECFDF5),
    onSecondaryContainer = Emerald700,
    tertiary = Amber500,
    onTertiary = Ink900,
    tertiaryContainer = Color(0xFFFFFBEB),
    onTertiaryContainer = Amber700,
    error = Rose700,
    onError = Color.White,
    background = Ink50,
    onBackground = Ink900,
    surface = Color.White,
    onSurface = Ink900,
    surfaceVariant = Ink100,
    onSurfaceVariant = Ink600,
    outline = Ink200,
    outlineVariant = Ink100,
)

private val DarkScheme = darkColorScheme(
    primary = Brand300,
    onPrimary = Brand900,
    primaryContainer = Color(0xFF27235E),
    onPrimaryContainer = Brand200,
    secondary = Color(0xFF34D399),
    onSecondary = Color(0xFF062E24),
    secondaryContainer = Color(0xFF064E3B),
    onSecondaryContainer = Color(0xFFA7F3D0),
    tertiary = Color(0xFFFBBF24),
    onTertiary = Color(0xFF451A03),
    tertiaryContainer = Color(0xFF451A03),
    onTertiaryContainer = Color(0xFFFCD34D),
    error = Color(0xFFFDA4AF),
    onError = Color(0xFF4C0519),
    background = DarkBackground,
    onBackground = DarkOnSurface,
    surface = DarkSurface,
    onSurface = DarkOnSurface,
    surfaceVariant = DarkSurfaceVariant,
    onSurfaceVariant = Color(0xFFBAC5D5),
    outline = DarkOutline,
    outlineVariant = DarkSurfaceVariant,
)

/**
 * Dynamic colour is intentionally not supported: Material You would repaint the
 * brand indigo with the user's wallpaper, and indigo-vs-emerald carries meaning
 * (brand vs legal). Light / dark / system only.
 */
@Composable
fun RollSenseTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    CompositionLocalProvider(
        LocalExtendedColors provides if (darkTheme) DarkExtended else LightExtended,
    ) {
        MaterialTheme(
            colorScheme = if (darkTheme) DarkScheme else LightScheme,
            typography = RollSenseTypography,
            content = content,
        )
    }
}
