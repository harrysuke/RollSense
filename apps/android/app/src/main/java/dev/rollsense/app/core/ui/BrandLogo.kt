package dev.rollsense.app.core.ui

import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.size
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.rollsense.app.R
import dev.rollsense.app.core.designsystem.ManropeFamily
import dev.rollsense.app.core.designsystem.extended

/**
 * The RollSense logo tile used inside the app.
 *
 * The artwork is the same four belt-colour bands + interlaced RS mark as the
 * launcher icon and splash, rasterised from `brand/out/mobile/logo_tile-*.png`
 * by `brand/src/mobile_assets.js`. Loading a PNG guarantees the in-app mark
 * matches the home-screen icon pixel-for-pixel, without paying for complex
 * path parsing and mask knockouts on every frame.
 *
 * For sizes above 48dp the large 512px asset is used automatically because the
 * density bucket PNGs would be upscaled; callers can override with
 * [useLargeAsset].
 */
@Composable
fun BrandLogo(
    size: Dp = 27.dp,
    modifier: Modifier = Modifier,
    useLargeAsset: Boolean = size > 48.dp,
) {
    val res = if (useLargeAsset) R.drawable.logo_tile_large else R.drawable.logo_tile
    Image(
        painter = painterResource(id = res),
        contentDescription = null,
        modifier = modifier.size(size),
        contentScale = ContentScale.Fit,
    )
}

/** Logo tile plus the Manrope wordmark, for brand app bars. */
@Composable
fun BrandLockup(
    title: String,
    modifier: Modifier = Modifier,
    tileSize: Dp = 27.dp,
) {
    Row(
        modifier = modifier,
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(9.dp),
    ) {
        BrandLogo(size = tileSize)
        Text(
            text = title,
            style = MaterialTheme.typography.titleSmall.copy(
                fontFamily = ManropeFamily,
                fontWeight = FontWeight.ExtraBold,
                fontSize = 14.sp,
                letterSpacing = (-0.14).sp,
            ),
            color = MaterialTheme.extended.text,
        )
    }
}
