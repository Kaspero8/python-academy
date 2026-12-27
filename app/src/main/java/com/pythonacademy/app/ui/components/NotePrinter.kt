package com.pythonacademy.app.ui.components

import android.content.Context
import android.print.PrintAttributes
import android.print.PrintManager
import android.webkit.WebView
import android.webkit.WebViewClient
import com.pythonacademy.app.data.content.Lesson

/**
 * Печать конспекта или сохранение в PDF через системный диалог печати Android
 * («Сохранить как PDF» есть на любом телефоне, разрешения не нужны).
 */
object NotePrinter {
    /** WebView должен жить, пока система готовит документ. */
    private var keepAlive: WebView? = null

    fun print(context: Context, lesson: Lesson) {
        val html = html(lesson)
        val web = WebView(context)
        // Страница конспекта — статичный HTML: скрипты и доступ к файлам не нужны.
        web.settings.javaScriptEnabled = false
        web.settings.allowFileAccess = false
        web.settings.allowContentAccess = false
        web.webViewClient = object : WebViewClient() {
            override fun onPageFinished(view: WebView, url: String?) {
                val pm = context.getSystemService(Context.PRINT_SERVICE) as PrintManager
                val name = "Конспект — ${lesson.note.title}"
                pm.print(name, view.createPrintDocumentAdapter(name), PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.ISO_A4).build())
                keepAlive = null
            }
        }
        keepAlive = web
        web.loadDataWithBaseURL(null, html, "text/html", "utf-8", null)
    }

    fun esc(s: String) = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    /** Простая разметка конспекта: `код` и **жирный**. */
    private fun inline(s: String) = esc(s)
        .replace(Regex("`([^`]+)`"), "<code>$1</code>")
        .replace(Regex("\\*\\*([^*]+)\\*\\*"), "<b>$1</b>")

    fun html(lesson: Lesson): String {
        val n = lesson.note
        val sb = StringBuilder()
        sb.append(
            """<!doctype html><html><head><meta charset="utf-8"><style>
            body{font-family:sans-serif;color:#1d1d1f;margin:28px;line-height:1.5;font-size:13pt}
            h1{font-size:20pt;margin:0 0 4px} .meta{color:#6e6e73;font-size:10pt;margin-bottom:18px}
            h2{font-size:10pt;letter-spacing:.08em;color:#2f6fd6;margin:18px 0 6px;text-transform:uppercase}
            pre{background:#f5f5f7;border-radius:10px;padding:10px 12px;font-size:11pt;white-space:pre-wrap}
            code{font-family:monospace;background:#f5f5f7;padding:0 3px;border-radius:4px}
            ol,ul{margin:0;padding-left:22px} .foot{margin-top:28px;color:#8e8e93;font-size:9pt}
            </style></head><body>""",
        )
        sb.append("<h1>").append(esc(n.title)).append("</h1>")
        sb.append("<div class=meta>Python Academy · уровень ${lesson.levelId} · урок «").append(esc(lesson.title)).append("»</div>")
        sb.append("<h2>Определение</h2><p>").append(inline(n.definition)).append("</p>")
        if (n.rules.isNotEmpty()) sb.append("<h2>Правила</h2><ol>").append(n.rules.joinToString("") { "<li>${inline(it)}</li>" }).append("</ol>")
        if (n.syntax.isNotBlank()) sb.append("<h2>Синтаксис</h2><pre>").append(esc(n.syntax)).append("</pre>")
        if (n.code.isNotBlank()) sb.append("<h2>Пример кода</h2><pre>").append(esc(n.code)).append("</pre>")
        if (n.output.isNotBlank()) sb.append("<h2>Результат</h2><pre>").append(esc(n.output)).append("</pre>")
        if (n.remarks.isNotEmpty()) sb.append("<h2>Важно запомнить</h2><ul>").append(n.remarks.joinToString("") { "<li>${inline(it)}</li>" }).append("</ul>")
        sb.append("<div class=foot>Перепишите конспект в тетрадь от руки: так он запоминается лучше.</div></body></html>")
        return sb.toString()
    }
}
