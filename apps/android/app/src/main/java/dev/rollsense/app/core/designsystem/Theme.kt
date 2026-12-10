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
 * Tokens Material 3 has no slot for.
 *
 * Material's scheme covers primary/surface/outline, but this design leans on a
 * four-step surface ramp, a three-step text ramp and a hairline pair. Squeezing
 * those into `surfaceVariant`/`outline` would make the light theme fight the
 * dark one, so they get their own bag.
 */
@Immutable
data class ExtendedColors(
    val surface2: Color,
    val surface3: Color,
    val line: Color,
    val line2: Color,
    val text: Color,
    val text2: Color,
    val text3: Color,
    val brand: Color,
    val brandSolid: Color,
    val brandSoft: Color,
    val onBrandSolid: Color,
    val emerald: Color,
    val amber: Color,
    val rose: Color,
    val sky: Color,
    val violet: Color,
    val teal: Color,
    val tabBar: Color,
)

private val DarkExtended = ExtendedColors(
    surface2 = MatSurface2,
    surface3 = MatSurface3,
    line = MatLine,
    line2 = MatLine2,
    text = MatText,
    text2 = MatText2,
    text3 = MatText3,
    brand = Brand300,
    brandSolid = Brand600,
    brandSoft = Color(0x2E6366F1),
    onBrandSolid = Color.White,
    emerald = EmeraldDark,
    amber = AmberDark,
    rose = RoseDark,
    sky = SkyDark,
    violet = VioletDark,
    teal = TealDark,
    tabBar = MatTabBar,
)

private val LightExtended = ExtendedColors(
    surface2 = DaySurface2,
    surface3 = DaySurface3,
    line = DayLine,
    line2 = DayLine2,
    text = DayText,
    text2 = DayText2,
    text3 = DayText3,
    brand = Brand600,
    brandSolid = Brand600,
    brandSoft = Color(0x1A4F46E5),
    onBrandSolid = Color.White,
    emerald = EmeraldLight,
    amber = AmberLight,
    rose = RoseLight,
    sky = SkyLight,
    violet = VioletLight,
    teal = TealLight,
    tabBar = DayTabBar,
)

val LocalExtendedColors = staticCompositionLocalOf { DarkExtended }

/** Auto / Light / Dark, as the Profile screen's Appearance row exposes it. */
enum class ThemeMode { AUTO, LIGHT, DARK }

@Immutable
data class ThemeController(
    val mode: ThemeMode,
    val setMode: (ThemeMode) -> Unit,
)

val LocalThemeController = staticCompositionLocalOf {
    ThemeController(ThemeMode.AUTO) {}
}

private val DarkScheme = darkColorScheme(
    primary = Brand300,
    onPrimary = MatBg,
    primaryContainer = Color(0xFF27235E),
    onPrimaryContainer = Brand200,
    secondary = EmeraldDark,
    onSecondary = Color(0xFF062E24),
    secondaryContainer = Color(0xFF064E3B),
    onSecondaryContainer = Color(0xFFA7F3D0),
    tertiary = AmberDark,
    onTertiary = Color(0xFF451A03),
    tertiaryContainer = Color(0xFF451A03),
    onTertiaryContainer = Color(0xFFFCD34D),
    error = RoseDark,
    onError = Color(0xFF4C0519),
    errorContainer = Color(0xFF4C0519),
    onErrorContainer = Color(0xFFFFE4E6),
    background = MatBg,
    onBackground = MatText,
    surface = MatSurface,
    onSurface = MatText,
    surfaceVariant = MatSurface2,
    onSurfaceVariant = MatText2,
    outline = Color(0xFF2A3448),
    outlineVariant = MatSurface3,
)

private val LightScheme = lightColorScheme(
    primary = Brand600,
    onPrimary = Color.White,
    primaryContainer = Brand50,
    onPrimaryContainer = Brand900,
    secondary = EmeraldLight,
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFECFDF5),
    onSecondaryContainer = Color(0xFF047857),
    tertiary = AmberLight,
    onTertiary = Color.White,
    tertiaryContainer = Color(0xFFFFFBEB),
    onTertiaryContainer = Color(0xFFB45309),
    error = RoseLight,
    onError = Color.White,
    errorContainer = Color(0xFFFFE4E6),
    onErrorContainer = Color(0xFF9F1239),
    background = DayBg,
    onBackground = DayText,
    surface = DaySurface,
    onSurface = DayText,
    surfaceVariant = DaySurface2,
    onSurfaceVariant = DayText2,
    outline = Color(0xFFCBD5E1),
    outlineVariant = DaySurface3,
)

/**
 * Dynamic colour is deliberately not supported: Material You would repaint the
 * brand indigo with the user's wallpaper, and indigo-vs-emerald carries meaning
 * (brand vs legal). Auto / Light / Dark only.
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

/** Shortcut for the extended tokens, matching how `MaterialTheme` is read. */
val MaterialTheme.extended: ExtendedColors
    @Composable
    get() = LocalExtendedColors.current
