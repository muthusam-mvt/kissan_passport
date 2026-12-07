package com.kisanpassport.farmer.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable

private val LightColorScheme = lightColorScheme(
    primary = GreenPrimary,
    onPrimary = SurfaceWhite,
    primaryContainer = GreenBackground,
    onPrimaryContainer = GreenDark,
    secondary = GreenLight,
    onSecondary = SurfaceWhite,
    background = NeutralLight,
    surface = SurfaceWhite,
    onBackground = NeutralDark,
    onSurface = NeutralDark
)

@Composable
fun KisanPassportTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = LightColorScheme,
        typography = Typography,
        content = content
    )
}
