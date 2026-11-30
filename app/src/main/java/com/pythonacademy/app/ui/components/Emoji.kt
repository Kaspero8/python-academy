package com.pythonacademy.app.ui.components

import androidx.annotation.DrawableRes
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.text.InlineTextContent
import androidx.compose.foundation.text.appendInlineContent
import androidx.compose.material3.LocalTextStyle
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.Placeholder
import androidx.compose.ui.text.PlaceholderVerticalAlign
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.em
import com.pythonacademy.app.R

/**
 * Встроенные эмодзи Microsoft Fluent Emoji 3D (лицензия MIT, github.com/microsoft/fluentui-emoji).
 * Они выглядят одинаково на любом телефоне и не зависят от системного шрифта эмодзи.
 */
object Emojis {
    private val map: Map<String, Int> = mapOf(
        "🔥" to R.drawable.emoji_fire, "✅" to R.drawable.emoji_check, "⭐" to R.drawable.emoji_star,
        "❌" to R.drawable.emoji_cross, "⏳" to R.drawable.emoji_hourglass, "🐍" to R.drawable.emoji_snake,
        "❄" to R.drawable.emoji_snowflake, "🎉" to R.drawable.emoji_party, "🧊" to R.drawable.emoji_ice,
        "💡" to R.drawable.emoji_bulb, "👋" to R.drawable.emoji_wave, "📝" to R.drawable.emoji_memo,
        "⚠" to R.drawable.emoji_warning, "❓" to R.drawable.emoji_question, "✍" to R.drawable.emoji_writing,
        "🔒" to R.drawable.emoji_lock, "🎓" to R.drawable.emoji_grad, "🏅" to R.drawable.emoji_medal,
        "🏆" to R.drawable.emoji_trophy, "👑" to R.drawable.emoji_crown, "💯" to R.drawable.emoji_hundred,
        "📚" to R.drawable.emoji_books, "🚀" to R.drawable.emoji_rocket, "🎯" to R.drawable.emoji_target,
        "💾" to R.drawable.emoji_floppy, "🧠" to R.drawable.emoji_brain, "✨" to R.drawable.emoji_sparkles,
        "📅" to R.drawable.emoji_calendar, "📊" to R.drawable.emoji_chart, "💻" to R.drawable.emoji_laptop,
        "⏱" to R.drawable.emoji_stopwatch, "💪" to R.drawable.emoji_muscle, "🌱" to R.drawable.emoji_seedling,
    )

    /** Ищет известные эмодзи (с необязательным селектором варианта U+FE0F). */
    private val pattern = Regex("(?:" + map.keys.sortedByDescending { it.length }.joinToString("|") { Regex.escape(it) } + ")\uFE0F?")

    @DrawableRes
    fun res(emoji: String): Int? = map[emoji.removeSuffix("️")]

    fun contains(text: String) = pattern.containsMatchIn(text)

    /** Разбивает текст на обычные фрагменты и эмодзи. */
    fun split(text: String): List<Pair<String, Boolean>> {
        val out = mutableListOf<Pair<String, Boolean>>()
        var last = 0
        for (m in pattern.findAll(text)) {
            if (m.range.first > last) out += text.substring(last, m.range.first) to false
            out += m.value.removeSuffix("️") to true
            last = m.range.last + 1
        }
        if (last < text.length) out += text.substring(last) to false
        return out
    }

    /** Текст без эмодзи (для уведомлений, где картинку встроить нельзя). */
    fun strip(text: String): String = pattern.replace(text, "").replace(Regex(" {2,}"), " ").trim()
}

/** Отдельная картинка-эмодзи. */
@Composable
fun Emoji(emoji: String, size: Dp, modifier: Modifier = Modifier) {
    val res = Emojis.res(emoji)
    if (res != null) Image(painterResource(res), contentDescription = emoji, modifier = modifier.size(size))
    else androidx.compose.material3.Text(emoji, modifier = modifier)
}

/**
 * Замена material3.Text для строк: известные эмодзи рисуются картинками Fluent 3D
 * прямо внутри текста. Без эмодзи — обычный Text без накладных расходов.
 */
@Composable
fun Text(
    text: String,
    modifier: Modifier = Modifier,
    color: Color = Color.Unspecified,
    fontSize: TextUnit = TextUnit.Unspecified,
    fontStyle: FontStyle? = null,
    fontWeight: FontWeight? = null,
    fontFamily: FontFamily? = null,
    letterSpacing: TextUnit = TextUnit.Unspecified,
    textDecoration: TextDecoration? = null,
    textAlign: TextAlign? = null,
    lineHeight: TextUnit = TextUnit.Unspecified,
    overflow: TextOverflow = TextOverflow.Clip,
    softWrap: Boolean = true,
    maxLines: Int = Int.MAX_VALUE,
    minLines: Int = 1,
    onTextLayout: ((TextLayoutResult) -> Unit)? = null,
    style: TextStyle = LocalTextStyle.current,
) {
    if (!Emojis.contains(text)) {
        androidx.compose.material3.Text(
            text = text, modifier = modifier, color = color, fontSize = fontSize, fontStyle = fontStyle, fontWeight = fontWeight,
            fontFamily = fontFamily, letterSpacing = letterSpacing, textDecoration = textDecoration, textAlign = textAlign,
            lineHeight = lineHeight, overflow = overflow, softWrap = softWrap, maxLines = maxLines, minLines = minLines,
            onTextLayout = onTextLayout, style = style,
        )
        return
    }
    val (annotated, inline) = remember(text) { emojiAnnotated(AnnotatedString(text)) }
    androidx.compose.material3.Text(
        text = annotated, modifier = modifier, color = color, fontSize = fontSize, fontStyle = fontStyle, fontWeight = fontWeight,
            fontFamily = fontFamily, letterSpacing = letterSpacing, textDecoration = textDecoration, textAlign = textAlign,
            lineHeight = lineHeight, overflow = overflow, softWrap = softWrap, maxLines = maxLines, minLines = minLines,
        inlineContent = inline, onTextLayout = onTextLayout ?: {}, style = style,
    )
}

/** То же для AnnotatedString (например, теория с выделением кода). */
@Composable
fun Text(
    text: AnnotatedString,
    modifier: Modifier = Modifier,
    color: Color = Color.Unspecified,
    fontSize: TextUnit = TextUnit.Unspecified,
    fontStyle: FontStyle? = null,
    fontWeight: FontWeight? = null,
    fontFamily: FontFamily? = null,
    letterSpacing: TextUnit = TextUnit.Unspecified,
    textDecoration: TextDecoration? = null,
    textAlign: TextAlign? = null,
    lineHeight: TextUnit = TextUnit.Unspecified,
    overflow: TextOverflow = TextOverflow.Clip,
    softWrap: Boolean = true,
    maxLines: Int = Int.MAX_VALUE,
    minLines: Int = 1,
    inlineContent: Map<String, InlineTextContent> = mapOf(),
    onTextLayout: (TextLayoutResult) -> Unit = {},
    style: TextStyle = LocalTextStyle.current,
) {
    val (annotated, inline) = remember(text) {
        if (Emojis.contains(text.text)) emojiAnnotated(text) else text to emptyMap()
    }
    androidx.compose.material3.Text(
        text = annotated, modifier = modifier, color = color, fontSize = fontSize, fontStyle = fontStyle, fontWeight = fontWeight,
            fontFamily = fontFamily, letterSpacing = letterSpacing, textDecoration = textDecoration, textAlign = textAlign,
            lineHeight = lineHeight, overflow = overflow, softWrap = softWrap, maxLines = maxLines, minLines = minLines,
        inlineContent = inlineContent + inline, onTextLayout = onTextLayout, style = style,
    )
}

private fun emojiAnnotated(source: AnnotatedString): Pair<AnnotatedString, Map<String, InlineTextContent>> {
    val inline = mutableMapOf<String, InlineTextContent>()
    val text = source.text
    val result = buildAnnotatedString {
        var pos = 0
        for ((part, isEmoji) in Emojis.split(text)) {
            val start = text.indexOf(part, pos).let { if (it < 0) pos else it }
            val rawLen = if (isEmoji && text.startsWith(part + "️", start)) part.length + 1 else part.length
            if (isEmoji) {
                val id = "emoji:$part"
                appendInlineContent(id, part)
                if (id !in inline) {
                    val res = Emojis.res(part)!!
                    inline[id] = InlineTextContent(Placeholder(1.25.em, 1.25.em, PlaceholderVerticalAlign.TextCenter)) {
                        Image(painterResource(res), contentDescription = part, modifier = Modifier.fillMaxSize())
                    }
                }
            } else {
                append(source.subSequence(start, start + rawLen))
            }
            pos = start + rawLen
        }
    }
    return result to inline
}
