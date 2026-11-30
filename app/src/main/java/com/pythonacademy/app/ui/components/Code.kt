package com.pythonacademy.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material3.AssistChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.pythonacademy.app.data.python.PyError
import com.pythonacademy.app.ui.theme.LocalCodeColors
import com.pythonacademy.app.ui.theme.Mono

/** Код только для чтения: подсветка, номера строк, копирование. */
@Composable
fun CodeBlock(code: String, modifier: Modifier = Modifier, showLineNumbers: Boolean = true, copyable: Boolean = true, fontSize: Int = 13) {
    val c = LocalCodeColors.current
    val clipboard = LocalClipboardManager.current
    val highlighted = remember(code, c) { SyntaxHighlighter.highlight(code, c) }
    val style = TextStyle(fontFamily = Mono, fontSize = fontSize.sp, lineHeight = (fontSize * 1.45).sp, color = c.text)
    Box(modifier.fillMaxWidth().background(c.background, RoundedCornerShape(12.dp))) {
        Row(Modifier.padding(start = 8.dp, top = 10.dp, bottom = 10.dp, end = if (copyable) 40.dp else 10.dp)) {
            if (showLineNumbers) {
                val count = code.count { it == '\n' } + 1
                Text(
                    (1..count).joinToString("\n"), style = style.copy(color = c.lineNumber, textAlign = TextAlign.End),
                    modifier = Modifier.widthIn(min = 18.dp),
                )
                Spacer(Modifier.width(10.dp))
            }
            SelectionContainer(Modifier.horizontalScroll(rememberScrollState())) {
                Text(highlighted, style = style, softWrap = false)
            }
        }
        if (copyable) {
            IconButton(onClick = { clipboard.setText(AnnotatedString(code)) }, modifier = Modifier.align(androidx.compose.ui.Alignment.TopEnd)) {
                Icon(Icons.Default.ContentCopy, contentDescription = "Скопировать код", tint = c.lineNumber)
            }
        }
    }
}

/** Область вывода программы. */
@Composable
fun OutputBlock(
    output: String,
    error: PyError?,
    modifier: Modifier = Modifier,
    running: Boolean = false,
    durationMs: Long? = null,
    inputSlot: (@Composable () -> Unit)? = null,
) {
    val c = LocalCodeColors.current
    Column(
        modifier.fillMaxWidth().background(c.background, RoundedCornerShape(12.dp))
            .border(1.dp, MaterialTheme.colorScheme.outlineVariant, RoundedCornerShape(12.dp)).padding(12.dp),
    ) {
        Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
            Text("Вывод", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary, modifier = Modifier.weight(1f))
            if (running) Text("выполняется…", style = MaterialTheme.typography.labelMedium)
            else if (durationMs != null) Text("$durationMs мс", style = MaterialTheme.typography.labelMedium, color = c.lineNumber)
        }
        Spacer(Modifier.padding(top = 4.dp))
        SelectionContainer {
            Text(
                if (output.isEmpty() && error == null && !running) "(программа ничего не вывела)" else output,
                style = TextStyle(fontFamily = Mono, fontSize = 13.sp, lineHeight = 19.sp, color = if (output.isEmpty()) c.lineNumber else c.output),
            )
        }
        inputSlot?.invoke()
        if (error != null) ErrorExplanation(error)
    }
}

@Composable
fun ErrorExplanation(error: PyError) {
    val c = LocalCodeColors.current
    Column(Modifier.padding(top = 8.dp)) {
        SelectionContainer {
            Text(
                error.traceback.ifBlank { "${error.type}: ${error.message}" }.trimEnd(),
                style = TextStyle(fontFamily = Mono, fontSize = 12.sp, lineHeight = 17.sp, color = MaterialTheme.colorScheme.error),
            )
        }
        if (error.explanation.isNotBlank()) {
            Spacer(Modifier.padding(top = 6.dp))
            Column(Modifier.fillMaxWidth().background(MaterialTheme.colorScheme.errorContainer, RoundedCornerShape(10.dp)).padding(10.dp)) {
                Text(
                    "Что случилось" + (error.line?.let { " (строка $it)" } ?: ""),
                    style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onErrorContainer,
                )
                Text(error.explanation, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onErrorContainer)
            }
        }
    }
}

/** Редактор кода: подсветка, номера строк, автоотступы. */
@Composable
fun CodeEditor(
    value: TextFieldValue,
    onValueChange: (TextFieldValue) -> Unit,
    modifier: Modifier = Modifier,
    fontSize: Int = 14,
    minLines: Int = 8,
    errorLine: Int? = null,
    readOnly: Boolean = false,
) {
    val c = LocalCodeColors.current
    val style = TextStyle(fontFamily = Mono, fontSize = fontSize.sp, lineHeight = (fontSize * 1.45).sp, color = c.text)
    val transformation = remember(c) { PythonVisualTransformation(c) }
    val lines = value.text.count { it == '\n' } + 1
    Row(
        modifier.fillMaxWidth().heightIn(min = (minLines * fontSize * 1.45).dp)
            .background(c.background, RoundedCornerShape(12.dp))
            .border(1.dp, MaterialTheme.colorScheme.outlineVariant, RoundedCornerShape(12.dp))
            .padding(vertical = 10.dp),
    ) {
        Column(Modifier.padding(start = 6.dp, end = 8.dp)) {
            val numbers = buildString {
                for (i in 1..maxOf(lines, minLines)) { if (i > 1) append('\n'); append(if (i <= lines) i.toString() else "") }
            }
            Text(
                numbers,
                style = style.copy(color = c.lineNumber, textAlign = TextAlign.End),
                modifier = Modifier.widthIn(min = 22.dp),
            )
        }
        Box(Modifier.weight(1f).horizontalScroll(rememberScrollState())) {
            BasicTextField(
                value = value,
                onValueChange = { onValueChange(autoIndent(value, autoClose(value, it))) },
                textStyle = style,
                cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
                visualTransformation = transformation,
                readOnly = readOnly,
                modifier = Modifier.widthIn(min = 600.dp).padding(end = 12.dp),
                minLines = minLines,
            )
        }
    }
    if (errorLine != null) {
        Text("Ошибка в строке $errorLine", color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.labelMedium, modifier = Modifier.padding(top = 4.dp))
    }
}

/** После Enter переносит отступ предыдущей строки, после «:» добавляет 4 пробела. */
fun autoIndent(old: TextFieldValue, new: TextFieldValue): TextFieldValue {
    val o = old.text
    val n = new.text
    if (n.length != o.length + 1) return new
    val pos = new.selection.start
    if (pos < 1 || n[pos - 1] != '\n' || !new.selection.collapsed) return new
    val lineStart = n.lastIndexOf('\n', pos - 2).let { if (it < 0) 0 else it + 1 }
    val prevLine = n.substring(lineStart, pos - 1)
    var indent = prevLine.takeWhile { it == ' ' }
    if (prevLine.trimEnd().endsWith(":")) indent += "    "
    if (indent.isEmpty()) return new
    val text = n.substring(0, pos) + indent + n.substring(pos)
    return TextFieldValue(text, TextRange(pos + indent.length))
}

private val CLOSING = mapOf('(' to ')', '[' to ']', '{' to '}', '"' to '"', '\'' to '\'')

/**
 * Автозакрытие скобок и кавычек: после «(» сразу появляется «)», курсор — между ними.
 * Если следующий символ уже такая же закрывающая скобка, она «перешагивается».
 */
fun autoClose(old: TextFieldValue, new: TextFieldValue): TextFieldValue {
    val o = old.text
    val n = new.text
    if (n.length != o.length + 1 || !new.selection.collapsed || !old.selection.collapsed) return new
    val pos = new.selection.start
    if (pos < 1 || old.selection.start != pos - 1) return new
    if (n.substring(0, pos - 1) != o.substring(0, pos - 1) || n.substring(pos) != o.substring(pos - 1)) return new
    val ch = n[pos - 1]
    val next = n.getOrNull(pos)
    // Перешагиваем уже стоящую закрывающую скобку или кавычку.
    if (ch in CLOSING.values && next == ch) {
        return TextFieldValue(o, TextRange(pos))
    }
    val close = CLOSING[ch] ?: return new
    if (next != null && (next.isLetterOrDigit() || next == '_')) return new
    if (ch == '"' || ch == '\'') {
        val prev = n.getOrNull(pos - 2)
        if (prev != null && (prev.isLetterOrDigit() || prev == ch)) return new // f"…", it's, """
    }
    return TextFieldValue(n.substring(0, pos) + close + n.substring(pos), TextRange(pos))
}

/** Вставка текста в позицию курсора (для панели символов). */
fun TextFieldValue.insert(s: String, cursorBack: Int = 0): TextFieldValue {
    val start = selection.min
    val end = selection.max
    val t = text.substring(0, start) + s + text.substring(end)
    return TextFieldValue(t, TextRange(start + s.length - cursorBack))
}

fun TextFieldValue.unindent(): TextFieldValue {
    val pos = selection.start
    val lineStart = text.lastIndexOf('\n', pos - 1).let { if (it < 0) 0 else it + 1 }
    val spaces = text.substring(lineStart).takeWhile { it == ' ' }.length.coerceAtMost(4)
    if (spaces == 0) return this
    val t = text.removeRange(lineStart, lineStart + spaces)
    return TextFieldValue(t, TextRange((pos - spaces).coerceAtLeast(lineStart)))
}

/** Панель символов для программирования: то, чего не хватает на обычной клавиатуре. */
@Composable
fun SymbolBar(value: TextFieldValue, onValueChange: (TextFieldValue) -> Unit, modifier: Modifier = Modifier) {
    val keys = listOf(
        "Tab" to "    ", "⇤" to "", "(" to "()", ")" to ")", ":" to ":", "\"" to "\"\"", "'" to "''", "[" to "[]", "]" to "]",
        "{" to "{}", "}" to "}", "=" to "=", "==" to " == ", "+" to "+", "-" to "-", "*" to "*", "/" to "/", "%" to "%",
        "<" to "<", ">" to ">", "!=" to " != ", "_" to "_", "," to ", ", "." to ".", "#" to "# ", "\\n" to "\\n",
        "print" to "print()", "input" to "input()", "def" to "def ():", "if" to "if :", "for" to "for  in :",
        "while" to "while :", "return" to "return ", "f\"\"" to "f\"\"",
    )
    Row(
        modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(vertical = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Spacer(Modifier.width(2.dp))
        keys.forEach { (label, ins) ->
            AssistChip(
                onClick = {
                    val back = when (label) {
                        "(", "\"", "'", "[", "{", "print", "input", "f\"\"" -> 1
                        "def" -> 4
                        "if", "while" -> 1
                        "for" -> 5
                        else -> 0
                    }
                    onValueChange(if (label == "⇤") value.unindent() else value.insert(ins, back))
                },
                label = { Text(label, fontFamily = Mono) },
            )
        }
        Spacer(Modifier.width(2.dp))
    }
}

val ContentPadding = PaddingValues(16.dp)

@Composable
fun ScrollColumn(modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    Column(modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) { content() }
}
