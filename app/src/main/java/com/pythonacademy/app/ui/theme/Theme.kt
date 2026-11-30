package com.pythonacademy.app.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import androidx.glance.material3.ColorProviders

// Палитра в стиле Python: синий и жёлтый из логотипа.
val PythonBlue = Color(0xFF3776AB)
val PythonBlueDark = Color(0xFF1F4E79)
val PythonYellow = Color(0xFFFFD43B)
val PythonYellowDark = Color(0xFFE0B000)
val Success = Color(0xFF2E7D32)
val ErrorRed = Color(0xFFC62828)
val FireOrange = Color(0xFFFF7A1A)
val FreezeBlue = Color(0xFF64B5F6)

val LightColors: ColorScheme = lightColorScheme(
    primary = Color(0xFF2B63A0),
    onPrimary = Color.White,
    primaryContainer = Color(0xFFD5E3FF),
    onPrimaryContainer = Color(0xFF001C3B),
    secondary = Color(0xFF7A5D00),
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFFFE08A),
    onSecondaryContainer = Color(0xFF261A00),
    tertiary = Color(0xFF2E7D5B),
    onTertiary = Color.White,
    tertiaryContainer = Color(0xFFB2F1D3),
    onTertiaryContainer = Color(0xFF002114),
    background = Color(0xFFFAF9FD),
    onBackground = Color(0xFF1A1C20),
    surface = Color(0xFFFAF9FD),
    onSurface = Color(0xFF1A1C20),
    surfaceVariant = Color(0xFFE0E2EC),
    onSurfaceVariant = Color(0xFF43474E),
    surfaceContainer = Color(0xFFEEEDF2),
    surfaceContainerHigh = Color(0xFFE8E7EC),
    surfaceContainerLow = Color(0xFFF4F3F8),
    outline = Color(0xFF74777F),
    error = ErrorRed,
)

val DarkColors: ColorScheme = darkColorScheme(
    primary = Color(0xFFA7C8FF),
    onPrimary = Color(0xFF003060),
    primaryContainer = Color(0xFF1F4E79),
    onPrimaryContainer = Color(0xFFD5E3FF),
    secondary = Color(0xFFFFD43B),
    onSecondary = Color(0xFF3F2E00),
    secondaryContainer = Color(0xFF5C4600),
    onSecondaryContainer = Color(0xFFFFE08A),
    tertiary = Color(0xFF96D5B7),
    onTertiary = Color(0xFF003825),
    tertiaryContainer = Color(0xFF0F5139),
    onTertiaryContainer = Color(0xFFB2F1D3),
    background = Color(0xFF121418),
    onBackground = Color(0xFFE3E2E6),
    surface = Color(0xFF121418),
    onSurface = Color(0xFFE3E2E6),
    surfaceVariant = Color(0xFF2E3138),
    onSurfaceVariant = Color(0xFFC4C6CF),
    surfaceContainer = Color(0xFF1E2025),
    surfaceContainerHigh = Color(0xFF282A2F),
    surfaceContainerLow = Color(0xFF1A1C20),
    outline = Color(0xFF8E9099),
    error = Color(0xFFFFB4AB),
)

/** Цвета подсветки синтаксиса. */
@Immutable
data class CodeColors(
    val background: Color,
    val text: Color,
    val keyword: Color,
    val builtin: Color,
    val string: Color,
    val number: Color,
    val comment: Color,
    val decorator: Color,
    val lineNumber: Color,
    val output: Color,
)

val LightCode = CodeColors(
    background = Color(0xFFF6F8FA), text = Color(0xFF1F2328), keyword = Color(0xFF8250DF), builtin = Color(0xFF0550AE),
    string = Color(0xFF0A7D3A), number = Color(0xFFB35900), comment = Color(0xFF6E7781), decorator = Color(0xFF953800),
    lineNumber = Color(0xFF8C959F), output = Color(0xFF1F2328),
)
val DarkCode = CodeColors(
    background = Color(0xFF0D1117), text = Color(0xFFE6EDF3), keyword = Color(0xFFD2A8FF), builtin = Color(0xFF79C0FF),
    string = Color(0xFFA5D6A7), number = Color(0xFFFFA657), comment = Color(0xFF8B949E), decorator = Color(0xFFFFD43B),
    lineNumber = Color(0xFF6E7681), output = Color(0xFFE6EDF3),
)

val LocalCodeColors = staticCompositionLocalOf { LightCode }

val Mono = FontFamily.Monospace

private val AppTypography = Typography().let { t ->
    t.copy(
        headlineSmall = t.headlineSmall.copy(fontWeight = FontWeight.SemiBold),
        titleLarge = t.titleLarge.copy(fontWeight = FontWeight.SemiBold),
        titleMedium = t.titleMedium.copy(fontWeight = FontWeight.SemiBold),
    )
}

val CodeStyle = TextStyle(fontFamily = Mono, fontSize = 14.sp, lineHeight = 20.sp)

@Composable
fun PythonAcademyTheme(themeMode: String = "system", content: @Composable () -> Unit) {
    val dark = when (themeMode) {
        "light" -> false
        "dark" -> true
        else -> isSystemInDarkTheme()
    }
    androidx.compose.runtime.CompositionLocalProvider(LocalCodeColors provides if (dark) DarkCode else LightCode) {
        MaterialTheme(colorScheme = if (dark) DarkColors else LightColors, typography = AppTypography, content = content)
    }
}

object WidgetColors {
    val colors = ColorProviders(light = LightColors, dark = DarkColors)
}
