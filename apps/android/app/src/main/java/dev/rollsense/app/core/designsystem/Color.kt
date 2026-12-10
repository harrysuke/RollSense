package dev.rollsense.app.core.designsystem

import androidx.compose.ui.graphics.Color

/**
 * Palette for `docs/design/mobile-ui.html`.
 *
 * The design is dark-first: the app ships a near-black mat background with a
 * four-step surface ramp, and the light theme is a re-cut of the same ramp
 * rather than an inversion. Values are copied from the design file's `.viewport`
 * token block so the Compose app and the HTML spec cannot drift.
 *
 * Nothing outside this file and [Theme] should declare a raw colour.
 */

// --- brand indigo ------------------------------------------------------------
// `brand` is the readable-on-surface tint (indigo-300 in the dark theme,
// indigo-600 in light); `brandSolid` is the fill used by primary buttons and the
// focus node, and stays indigo-600 in both themes so a CTA never looks disabled.
val Brand50 = Color(0xFFEEF2FF)
val Brand100 = Color(0xFFE0E7FF)
val Brand200 = Color(0xFFC7D2FE)
val Brand300 = Color(0xFFA5B4FC)
val Brand500 = Color(0xFF6366F1)
val Brand600 = Color(0xFF4F46E5)
val Brand700 = Color(0xFF4338CA)
val Brand900 = Color(0xFF312E81)

// --- dark surface ramp -------------------------------------------------------
val MatBg = Color(0xFF0A0E17)
val MatSurface = Color(0xFF121826)
val MatSurface2 = Color(0xFF182032)
val MatSurface3 = Color(0xFF1E2740)
val MatText = Color(0xFFF1F5FB)
val MatText2 = Color(0xFF9BA9BF)
val MatText3 = Color(0xFF67748B)
val MatLine = Color(0x14FFFFFF)
val MatLine2 = Color(0x24FFFFFF)
val MatTabBar = Color(0xDC0C111B)

// --- light surface ramp ------------------------------------------------------
val DayBg = Color(0xFFF4F6FB)
val DaySurface = Color(0xFFFFFFFF)
val DaySurface2 = Color(0xFFF8FAFD)
val DaySurface3 = Color(0xFFEEF1F8)
val DayText = Color(0xFF0F172A)
val DayText2 = Color(0xFF52607A)
val DayText3 = Color(0xFF6B7A92)
val DayLine = Color(0x160F172A)
val DayLine2 = Color(0x290F172A)
val DayTabBar = Color(0xE6FFFFFF)

// --- ink ramp (kept for belt labels and legacy call sites) -------------------
val Ink50 = Color(0xFFF8FAFC)
val Ink100 = Color(0xFFF1F5F9)
val Ink200 = Color(0xFFE2E8F0)
val Ink400 = Color(0xFF94A3B8)
val Ink500 = Color(0xFF64748B)
val Ink600 = Color(0xFF475569)
val Ink700 = Color(0xFF334155)
val Ink800 = Color(0xFF1E293B)
val Ink900 = Color(0xFF0F172A)

// --- semantic ----------------------------------------------------------------
val EmeraldDark = Color(0xFF34D399)
val EmeraldLight = Color(0xFF059669)
val AmberDark = Color(0xFFFBBF24)
val AmberLight = Color(0xFFB45309)
val RoseDark = Color(0xFFFB7185)
val RoseLight = Color(0xFFBE123C)
val SkyDark = Color(0xFF38BDF8)
val SkyLight = Color(0xFF0369A1)
val VioletDark = Color(0xFFA78BFA)
val VioletLight = Color(0xFF6D28D9)
val TealDark = Color(0xFF2DD4BF)
val TealLight = Color(0xFF0F766E)

// --- transition types --------------------------------------------------------
// Fixed in both themes: these hues are the graph legend, and a legend that
// shifts with the theme is not a legend. Dash patterns in `GraphCanvas` carry
// the same information for anyone who cannot separate the hues.
val TypeSubmission = Color(0xFFE11D48)
val TypeSweep = Color(0xFF059669)
val TypePass = Color(0xFF0284C7)
val TypeEscape = Color(0xFFD97706)
val TypeTakedown = Color(0xFF7C3AED)
val TypeThrow = Color(0xFF9333EA)
val TypePin = Color(0xFF4F46E5)
val TypeRecovery = Color(0xFFCA8A04)
val TypeTransition = Color(0xFF0D9488)
val TypeUnknown = Color(0xFF64748B)

// --- belts -------------------------------------------------------------------
// Same values the web's beltColor() uses.
val BeltWhite = Color(0xFFF1F5F9)
val BeltBlue = Color(0xFF2563EB)
val BeltPurple = Color(0xFF7C3AED)
val BeltBrown = Color(0xFF78350F)
val BeltBlack = Color(0xFF111827)
val BeltRed = Color(0xFFDC2626)
val BeltUnknown = Color(0xFF94A3B8)
