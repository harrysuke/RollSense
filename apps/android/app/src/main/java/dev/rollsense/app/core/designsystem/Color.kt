package dev.rollsense.app.core.designsystem

import androidx.compose.ui.graphics.Color

/**
 * Brand palette. These hex values are copied from
 * `apps/web/assets/css/main.css` so the app and the site are the same product.
 * Nothing else in the app should declare a raw colour.
 */

// Brand indigo
val Brand50 = Color(0xFFEEF2FF)
val Brand100 = Color(0xFFE0E7FF)
val Brand200 = Color(0xFFC7D2FE)
val Brand300 = Color(0xFFA5B4FC)
val Brand500 = Color(0xFF6366F1)
val Brand600 = Color(0xFF4F46E5)
val Brand700 = Color(0xFF4338CA)
val Brand900 = Color(0xFF312E81)

// Ink (slate) ramp — light theme
val Ink50 = Color(0xFFF8FAFC)
val Ink100 = Color(0xFFF1F5F9)
val Ink200 = Color(0xFFE2E8F0)
val Ink400 = Color(0xFF94A3B8)
val Ink500 = Color(0xFF64748B)
val Ink600 = Color(0xFF475569)
val Ink700 = Color(0xFF334155)
val Ink800 = Color(0xFF1E293B)
val Ink900 = Color(0xFF0F172A)

// Ink ramp — dark theme surfaces (mirrors the .dark block in main.css)
val DarkBackground = Color(0xFF0C1220)
val DarkSurface = Color(0xFF161F33)
val DarkSurfaceVariant = Color(0xFF27334A)
val DarkOnSurface = Color(0xFFF4F8FC)
val DarkOutline = Color(0xFF374661)

// Semantic
val Emerald500 = Color(0xFF10B981)
val Emerald700 = Color(0xFF047857)
val Amber500 = Color(0xFFF59E0B)
val Amber700 = Color(0xFFB45309)
val Rose700 = Color(0xFFBE123C)

// Belt ramp — same values the web's beltColor() uses.
val BeltWhite = Color(0xFFE2E8F0)
val BeltBlue = Color(0xFF2563EB)
val BeltPurple = Color(0xFF7C3AED)
val BeltBrown = Color(0xFF92400E)
val BeltBlack = Color(0xFF1E293B)
val BeltRed = Color(0xFFDC2626)
val BeltUnknown = Color(0xFF94A3B8)
