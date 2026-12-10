package dev.rollsense.app.feature.profile

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil3.compose.SubcomposeAsyncImage
import coil3.compose.SubcomposeAsyncImageContent
import coil3.request.ImageRequest
import coil3.request.crossfade
import dev.rollsense.app.core.designsystem.ManropeFamily
import dev.rollsense.app.core.util.Gravatar

/**
 * The signed-in user's avatar.
 *
 * The picture is the Gravatar for the account's email, so it follows the user
 * across devices without the app ever storing or uploading an image. The
 * initials tile stays underneath as the base layer and is what shows while the
 * picture loads and when it cannot load — which is the common case offline,
 * because Gravatar is a remote service and this app promises to work without
 * one. That ordering is the whole reason the initials tile exists: it is the
 * fallback, not a placeholder for one.
 */
@Composable
fun AvatarTile(
    email: String,
    displayName: String,
    modifier: Modifier = Modifier,
    size: Dp = 56.dp,
) {
    val density = LocalDensity.current
    val context = LocalContext.current

    // Ask for device pixels so the image is never fetched twice for the same
    // slot at two densities, and never upscaled from a fetch that was too small.
    val sizePx = with(density) { size.toPx().toInt() }
    val model = remember(email, sizePx) {
        Gravatar.url(email, sizePx = sizePx)?.let {
            ImageRequest.Builder(context)
                .data(it)
                .crossfade(true)
                .build()
        }
    }

    Box(
        modifier = modifier
            .size(size)
            .clip(RoundedCornerShape(18.dp))
            .background(
                Brush.linearGradient(listOf(Color(0xFF6366F1), Color(0xFF312E81))),
            ),
        contentAlignment = Alignment.Center,
    ) {
        if (model != null) {
            SubcomposeAsyncImage(
                model = model,
                contentDescription = null,
                modifier = Modifier.matchParentSize(),
                loading = { InitialsText(displayName) },
                error = { InitialsText(displayName) },
                success = { SubcomposeAsyncImageContent() },
            )
        } else {
            InitialsText(displayName)
        }
    }
}

@Composable
private fun InitialsText(displayName: String) {
    Text(
        text = displayName.trim().take(1).uppercase().ifBlank { "?" },
        style = MaterialTheme.typography.titleLarge.copy(
            fontFamily = ManropeFamily,
            fontWeight = FontWeight.ExtraBold,
            fontSize = 18.sp,
        ),
        color = Color.White,
    )
}
