package dev.rollsense.app.core.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dev.rollsense.app.core.designsystem.ManropeFamily
import dev.rollsense.app.core.designsystem.extended

/**
 * The 27dp logo tile. Delegates to [BrandLogo] so the app bar, login and
 * launcher icon all show the same striped RS artwork.
 */
@Composable
fun BrandTile(size: Int = 27) {
    BrandLogo(size = size.dp)
}

/**
 * 50dp bar shared by every tab screen. Home passes `brand = true` to show the
 * lockup; the others pass a plain title, matching the design's two app-bar
 * variants.
 */
@Composable
fun AppBar(
    title: String,
    modifier: Modifier = Modifier,
    brand: Boolean = false,
    actions: @Composable RowScope.() -> Unit = {},
) {
    val ext = MaterialTheme.extended
    Row(
        modifier = modifier
            .fillMaxWidth()
            .height(50.dp)
            .padding(horizontal = 18.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        if (brand) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(9.dp),
            ) {
                BrandTile()
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleSmall.copy(
                        fontFamily = ManropeFamily,
                        fontWeight = FontWeight.ExtraBold,
                        fontSize = 14.sp,
                        letterSpacing = (-0.14).sp,
                    ),
                    color = ext.text,
                )
            }
        } else {
            Text(
                text = title,
                style = MaterialTheme.typography.titleSmall.copy(
                    fontFamily = ManropeFamily,
                    fontWeight = FontWeight.ExtraBold,
                    fontSize = 15.sp,
                ),
                color = ext.text,
            )
        }
        Spacer(Modifier.weight(1f))
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(2.dp),
            content = actions,
        )
    }
}

/** Compact inline icon action sized for the app bar's 34dp hit target. */
@Composable
fun RowScope.BarIcon(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    onClick: () -> Unit,
    contentDescription: String? = null,
) {
    Box(Modifier.width(34.dp)) {
        IconSquare(icon = icon, onClick = onClick, contentDescription = contentDescription)
    }
}
