package com.pythonacademy.app.ui.components

import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.input.TextFieldValue

/**
 * История правок для кнопок «Отменить» и «Повторить».
 * Быстрый набор подряд (в пределах [mergeWindowMs]) объединяется в одну правку.
 */
class EditHistory(private val limit: Int = 200, private val mergeWindowMs: Long = 800) {
    private val undo = ArrayDeque<TextFieldValue>()
    private val redo = ArrayDeque<TextFieldValue>()
    private var lastPushAt = 0L

    val canUndo get() = undo.isNotEmpty()
    val canRedo get() = redo.isNotEmpty()

    /** Вызывается перед заменой [old] на [new]. Перемещение курсора правкой не считается. */
    fun record(old: TextFieldValue, new: TextFieldValue, now: Long) {
        if (old.text == new.text) return
        if (undo.isEmpty() || now - lastPushAt > mergeWindowMs) {
            undo.addLast(old)
            if (undo.size > limit) undo.removeFirst()
        }
        lastPushAt = now
        redo.clear()
    }

    fun undo(current: TextFieldValue): TextFieldValue? {
        val prev = undo.removeLastOrNull() ?: return null
        redo.addLast(current)
        lastPushAt = 0
        return prev
    }

    fun redo(current: TextFieldValue): TextFieldValue? {
        val next = redo.removeLastOrNull() ?: return null
        undo.addLast(current)
        lastPushAt = 0
        return next
    }

    fun reset() {
        undo.clear(); redo.clear(); lastPushAt = 0
    }
}

/** Поиск в тексте программы: все вхождения (без учёта регистра). */
object CodeSearch {
    fun matches(text: String, query: String): List<IntRange> {
        if (query.isEmpty()) return emptyList()
        val out = mutableListOf<IntRange>()
        var i = text.indexOf(query, 0, ignoreCase = true)
        while (i >= 0) {
            out += i until i + query.length
            i = text.indexOf(query, i + query.length.coerceAtLeast(1), ignoreCase = true)
        }
        return out
    }

    /** Следующее вхождение после курсора (по кругу). Возвращает значение с выделенным совпадением. */
    fun next(value: TextFieldValue, query: String): TextFieldValue? {
        val all = matches(value.text, query)
        if (all.isEmpty()) return null
        val from = value.selection.max
        val m = all.firstOrNull { it.first >= from } ?: all.first()
        return value.copy(selection = TextRange(m.first, m.last + 1))
    }
}
