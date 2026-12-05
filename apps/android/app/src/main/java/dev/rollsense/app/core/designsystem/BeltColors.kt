package dev.rollsense.app.core.designsystem

import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.ui.graphics.Color
import dev.rollsense.app.core.model.Belt

/**
 * Belt colours are a data encoding, not decoration, so they must not follow the
 * theme — a blue belt stays blue in dark mode. The label colour flips instead.
 */
object BeltColors {

    fun background(belt: Belt): Color = when (belt) {
        Belt.WHITE -> BeltWhite
        Belt.BLUE -> BeltBlue
        Belt.PURPLE -> BeltPurple
        Belt.BROWN -> BeltBrown
        Belt.BLACK -> BeltBlack
        Belt.RED -> BeltRed
        Belt.UNKNOWN -> BeltUnknown
    }

    @Composable
    @ReadOnlyComposable
    fun label(belt: Belt): Color = when (belt) {
        Belt.WHITE -> Ink900
        Belt.BLUE, Belt.PURPLE, Belt.BROWN, Belt.BLACK, Belt.RED -> Color.White
        Belt.UNKNOWN -> Ink900
    }
}
