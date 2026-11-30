package com.pythonacademy.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.pythonacademy.app.ui.theme.LocalCodeColors
import com.pythonacademy.app.ui.theme.Mono

/** Блоки упрощённой разметки теории. */
sealed interface Block {
    data class Heading(val text: String) : Block
    data class Paragraph(val text: String) : Block
    data class Bullet(val text: String) : Block
    data class Tip(val text: String) : Block
    data class Warning(val text: String) : Block
    data class Code(val code: String) : Block
}

object TheoryParser {
    fun parse(src: String): List<Block> {
        val out = mutableListOf<Block>()
        val lines = src.replace("\r\n", "\n").split("\n")
        var i = 0
        val para = StringBuilder()
        fun flush() { if (para.isNotBlank()) out += Block.Paragraph(para.toString().trim()); para.clear() }
        while (i < lines.size) {
            val l = lines[i]
            when {
                l.trimStart().startsWith("```") -> {
                    flush()
                    val code = StringBuilder()
                    i++
                    while (i < lines.size && !lines[i].trimStart().startsWith("```")) {
                        if (code.isNotEmpty()) code.append('\n')
                        code.append(lines[i]); i++
                    }
                    out += Block.Code(code.toString())
                }
                l.startsWith("## ") -> { flush(); out += Block.Heading(l.removePrefix("## ").trim()) }
                l.startsWith("# ") -> { flush(); out += Block.Heading(l.removePrefix("# ").trim()) }
                l.startsWith("- ") -> { flush(); out += Block.Bullet(l.removePrefix("- ").trim()) }
                l.startsWith("> ") -> { flush(); out += Block.Tip(l.removePrefix("> ").trim()) }
                l.startsWith("! ") -> { flush(); out += Block.Warning(l.removePrefix("! ").trim()) }
                l.isBlank() -> flush()
                else -> { if (para.isNotEmpty()) para.append(' '); para.append(l.trim()) }
            }
            i++
        }
        flush()
        return out
    }
}

/** **жирный** и `код` внутри строки. */
@Composable
fun inline(text: String): AnnotatedString {
    val c = LocalCodeColors.current
    val codeBg = c.background
    val codeFg = c.builtin
    return remember(text, c) {
        buildAnnotatedString {
            var i = 0
            while (i < text.length) {
                when {
                    text.startsWith("**", i) -> {
                        val e = text.indexOf("**", i + 2)
                        if (e < 0) { append(text.substring(i)); i = text.length } else {
                            pushStyle(SpanStyle(fontWeight = FontWeight.SemiBold)); append(text.substring(i + 2, e)); pop(); i = e + 2
                        }
                    }
                    text[i] == '`' -> {
                        val e = text.indexOf('`', i + 1)
                        if (e < 0) { append(text.substring(i)); i = text.length } else {
                            pushStyle(SpanStyle(fontFamily = Mono, background = codeBg, color = codeFg)); append(text.substring(i + 1, e)); pop(); i = e + 1
                        }
                    }
                    else -> { append(text[i]); i++ }
                }
            }
        }
    }
}

@Composable
fun RichText(src: String, modifier: Modifier = Modifier) {
    val blocks = remember(src) { TheoryParser.parse(src) }
    Column(modifier, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        blocks.forEach { b ->
            when (b) {
                is Block.Heading -> Text(b.text, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.primary, modifier = Modifier.padding(top = 8.dp))
                is Block.Paragraph -> Text(inline(b.text), style = MaterialTheme.typography.bodyLarge)
                is Block.Bullet -> Row {
                    Text("•  ", style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.primary)
                    Text(inline(b.text), style = MaterialTheme.typography.bodyLarge)
                }
                is Block.Tip -> Callout("💡", inline(b.text), MaterialTheme.colorScheme.tertiaryContainer, MaterialTheme.colorScheme.onTertiaryContainer)
                is Block.Warning -> Callout("⚠️", inline(b.text), MaterialTheme.colorScheme.secondaryContainer, MaterialTheme.colorScheme.onSecondaryContainer)
                is Block.Code -> CodeBlock(b.code)
            }
        }
    }
}

@Composable
fun Callout(icon: String, text: AnnotatedString, bg: Color, fg: Color) {
    Row(Modifier.fillMaxWidth().background(bg, RoundedCornerShape(12.dp)).padding(12.dp)) {
        Text("$icon  ", style = MaterialTheme.typography.bodyLarge)
        Text(text, style = MaterialTheme.typography.bodyMedium, color = fg)
    }
}
