package com.pythonacademy.app.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.Shapes
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.unit.dp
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
val FireOrange = Color(0xFFFF6B1A)
val FreezeBlue = Color(0xFF64B5F6)

// Минималистичная палитра: светлый «бумажный» фон, белые карточки, один акцент —
// синий Python; жёлтый — только для XP и наград, оранжевый — для огонька серии.
val LightColors: ColorScheme = lightColorScheme(
    primary = Color(0xFF2F6FD6),
    onPrimary = Color.White,
    primaryContainer = Color(0xFFE3ECFB),
    onPrimaryContainer = Color(0xFF0B2B5C),
    secondary = Color(0xFF8A6A00),
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFFFF3C4),
    onSecondaryContainer = Color(0xFF2B2100),
    tertiary = Color(0xFF248A5A),
    onTertiary = Color.White,
    tertiaryContainer = Color(0xFFDDF5E8),
    onTertiaryContainer = Color(0xFF00281A),
    background = Color(0xFFF5F5F7),
    onBackground = Color(0xFF1D1D1F),
    surface = Color(0xFFF5F5F7),
    onSurface = Color(0xFF1D1D1F),
    surfaceVariant = Color(0xFFE8E8ED),
    onSurfaceVariant = Color(0xFF6E6E73),
    surfaceContainerLowest = Color.White,
    surfaceContainerLow = Color(0xFFFAFAFC),
    surfaceContainer = Color.White,
    surfaceContainerHigh = Color(0xFFF0F0F3),
    surfaceContainerHighest = Color(0xFFE8E8ED),
    outline = Color(0xFFC7C7CC),
    outlineVariant = Color(0xFFE5E5EA),
    error = ErrorRed,
    errorContainer = Color(0xFFFDE7E7),
    onErrorContainer = Color(0xFF5F1010),
)

val DarkColors: ColorScheme = darkColorScheme(
    primary = Color(0xFF7FAEFF),
    onPrimary = Color(0xFF002E6B),
    primaryContainer = Color(0xFF1B2D4D),
    onPrimaryContainer = Color(0xFFDCE7FF),
    secondary = Color(0xFFFFD43B),
    onSecondary = Color(0xFF3F2E00),
    secondaryContainer = Color(0xFF3A3110),
    onSecondaryContainer = Color(0xFFFFEFA8),
    tertiary = Color(0xFF6FD3A0),
    onTertiary = Color(0xFF003822),
    tertiaryContainer = Color(0xFF12382A),
    onTertiaryContainer = Color(0xFFC9F2DC),
    background = Color(0xFF000000),
    onBackground = Color(0xFFF2F2F7),
    surface = Color(0xFF000000),
    onSurface = Color(0xFFF2F2F7),
    surfaceVariant = Color(0xFF2C2C2E),
    onSurfaceVariant = Color(0xFF9A9AA0),
    surfaceContainerLowest = Color(0xFF0A0A0B),
    surfaceContainerLow = Color(0xFF151517),
    surfaceContainer = Color(0xFF1C1C1E),
    surfaceContainerHigh = Color(0xFF2C2C2E),
    surfaceContainerHighest = Color(0xFF3A3A3C),
    outline = Color(0xFF48484A),
    outlineVariant = Color(0xFF2C2C2E),
    error = Color(0xFFFF8A80),
    errorContainer = Color(0xFF3D1414),
    onErrorContainer = Color(0xFFFFDAD6),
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
    background = Color(0xFFF5F5F7), text = Color(0xFF1F2328), keyword = Color(0xFF8250DF), builtin = Color(0xFF0550AE),
    string = Color(0xFF0A7D3A), number = Color(0xFFB35900), comment = Color(0xFF6E7781), decorator = Color(0xFF953800),
    lineNumber = Color(0xFF8C959F), output = Color(0xFF1F2328),
)
val DarkCode = CodeColors(
    background = Color(0xFF141416), text = Color(0xFFE6EDF3), keyword = Color(0xFFD2A8FF), builtin = Color(0xFF79C0FF),
    string = Color(0xFFA5D6A7), number = Color(0xFFFFA657), comment = Color(0xFF8B949E), decorator = Color(0xFFFFD43B),
    lineNumber = Color(0xFF6E7681), output = Color(0xFFE6EDF3),
)

val LocalCodeColors = staticCompositionLocalOf { LightCode }

val Mono = FontFamily.Monospace

private val AppTypography = Typography().let { t ->
    t.copy(
        // Крупные жирные заголовки и спокойный основной текст — как в системных приложениях iOS.
        displaySmall = t.displaySmall.copy(fontWeight = FontWeight.Bold, letterSpacing = (-0.5).sp),
        headlineMedium = t.headlineMedium.copy(fontWeight = FontWeight.Bold, letterSpacing = (-0.3).sp),
        headlineSmall = t.headlineSmall.copy(fontWeight = FontWeight.Bold, letterSpacing = (-0.2).sp),
        titleLarge = t.titleLarge.copy(fontWeight = FontWeight.SemiBold),
        titleMedium = t.titleMedium.copy(fontWeight = FontWeight.SemiBold),
        labelLarge = t.labelLarge.copy(fontWeight = FontWeight.SemiBold),
    )
}

private val AppShapes = Shapes(
    extraSmall = RoundedCornerShape(8.dp),
    small = RoundedCornerShape(12.dp),
    medium = RoundedCornerShape(18.dp),
    large = RoundedCornerShape(22.dp),
    extraLarge = RoundedCornerShape(28.dp),
)

val CodeStyle = TextStyle(fontFamily = Mono, fontSize = 14.sp, lineHeight = 20.sp)

@Composable
fun PythonAcademyTheme(themeMode: String = "system", content: @Composable () -> Unit) {
    val dark = when (themeMode) {
        "light" -> false
        "dark" -> true
        else -> isSystemInDarkTheme()
    }
    androidx.compose.runtime.CompositionLocalProvider(LocalCodeColors provides if (dark) DarkCode else LightCode) {
        MaterialTheme(colorScheme = if (dark) DarkColors else LightColors, typography = AppTypography, shapes = AppShapes, content = content)
    }
}

object WidgetColors {
    val colors = ColorProviders(light = LightColors, dark = DarkColors)
}
