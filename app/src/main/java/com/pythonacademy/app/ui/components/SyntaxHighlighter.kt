package com.pythonacademy.app.ui.components

import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.OffsetMapping
import androidx.compose.ui.text.input.TransformedText
import androidx.compose.ui.text.input.VisualTransformation
import com.pythonacademy.app.ui.theme.CodeColors

/** Подсветка синтаксиса Python. Не меняет текст, только раскрашивает его. */
object SyntaxHighlighter {
    val KEYWORDS = setOf(
        "False", "None", "True", "and", "as", "assert", "async", "await", "break", "class", "continue",
        "def", "del", "elif", "else", "except", "finally", "for", "from", "global", "if", "import", "in",
        "is", "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try", "while", "with", "yield",
        "match", "case",
    )
    val BUILTINS = setOf(
        "print", "input", "len", "range", "int", "float", "str", "bool", "list", "dict", "set", "tuple",
        "type", "isinstance", "sum", "min", "max", "abs", "round", "sorted", "reversed", "enumerate", "zip",
        "map", "filter", "open", "any", "all", "self", "super", "object", "Exception", "ValueError",
        "TypeError", "KeyError", "IndexError", "ZeroDivisionError", "NameError", "FileNotFoundError",
        "AttributeError", "StopIteration", "RuntimeError", "iter", "next", "chr", "ord", "hex", "bin",
        "divmod", "pow", "format", "repr", "hash", "id", "getattr", "setattr", "hasattr", "frozenset",
        "bytes", "property", "staticmethod", "classmethod", "__init__", "__name__", "__str__", "__repr__",
    )

    enum class Kind { KEYWORD, BUILTIN, STRING, NUMBER, COMMENT, DECORATOR, DEF_NAME }

    data class Token(val start: Int, val end: Int, val kind: Kind)

    fun tokenize(code: String): List<Token> {
        val out = ArrayList<Token>()
        var i = 0
        val n = code.length
        var prevWord: String? = null
        while (i < n) {
            val ch = code[i]
            when {
                ch == '#' -> {
                    val e = code.indexOf('\n', i).let { if (it < 0) n else it }
                    out += Token(i, e, Kind.COMMENT); i = e
                }
                ch == '"' || ch == '\'' || ((ch == 'f' || ch == 'r' || ch == 'b' || ch == 'F' || ch == 'R') && i + 1 < n && (code[i + 1] == '"' || code[i + 1] == '\'') && (i == 0 || !code[i - 1].isLetterOrDigit())) -> {
                    val s = i
                    if (ch != '"' && ch != '\'') i++
                    val q = code[i]
                    val triple = i + 2 < n && code[i + 1] == q && code[i + 2] == q
                    if (triple) {
                        val close = code.indexOf("$q$q$q", i + 3)
                        i = if (close < 0) n else close + 3
                    } else {
                        i++
                        while (i < n && code[i] != q && code[i] != '\n') {
                            if (code[i] == '\\' && i + 1 < n) i++
                            i++
                        }
                        if (i < n && code[i] == q) i++
                    }
                    out += Token(s, i, Kind.STRING)
                    prevWord = null
                }
                ch == '@' && (i == 0 || code[i - 1] == '\n' || code[i - 1] == ' ') -> {
                    val s = i; i++
                    while (i < n && (code[i].isLetterOrDigit() || code[i] == '_' || code[i] == '.')) i++
                    out += Token(s, i, Kind.DECORATOR)
                }
                ch.isDigit() -> {
                    val s = i
                    while (i < n && (code[i].isLetterOrDigit() || code[i] == '.' || code[i] == '_')) i++
                    out += Token(s, i, Kind.NUMBER)
                }
                ch.isLetter() || ch == '_' -> {
                    val s = i
                    while (i < n && (code[i].isLetterOrDigit() || code[i] == '_')) i++
                    val w = code.substring(s, i)
                    when {
                        prevWord == "def" || prevWord == "class" -> out += Token(s, i, Kind.DEF_NAME)
                        w in KEYWORDS -> out += Token(s, i, Kind.KEYWORD)
                        w in BUILTINS -> out += Token(s, i, Kind.BUILTIN)
                    }
                    prevWord = w
                    continue
                }
                else -> i++
            }
            if (!ch.isWhitespace()) prevWord = if (ch.isLetter()) prevWord else null
        }
        return out
    }

    fun highlight(code: String, c: CodeColors): AnnotatedString = buildAnnotatedString {
        append(code)
        for (t in tokenize(code)) {
            val style = when (t.kind) {
                Kind.KEYWORD -> SpanStyle(color = c.keyword, fontWeight = FontWeight.SemiBold)
                Kind.BUILTIN -> SpanStyle(color = c.builtin)
                Kind.STRING -> SpanStyle(color = c.string)
                Kind.NUMBER -> SpanStyle(color = c.number)
                Kind.COMMENT -> SpanStyle(color = c.comment, fontStyle = FontStyle.Italic)
                Kind.DECORATOR -> SpanStyle(color = c.decorator)
                Kind.DEF_NAME -> SpanStyle(color = c.builtin, fontWeight = FontWeight.SemiBold)
            }
            addStyle(style, t.start, t.end)
        }
    }
}

class PythonVisualTransformation(private val colors: CodeColors) : VisualTransformation {
    override fun filter(text: AnnotatedString): TransformedText =
        TransformedText(SyntaxHighlighter.highlight(text.text, colors), OffsetMapping.Identity)
}
