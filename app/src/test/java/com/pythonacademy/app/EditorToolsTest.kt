package com.pythonacademy.app

import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.input.TextFieldValue
import com.pythonacademy.app.domain.CourseSearch
import com.pythonacademy.app.data.content.ContentRepository
import com.pythonacademy.app.ui.components.CodeSearch
import com.pythonacademy.app.ui.components.EditHistory
import com.pythonacademy.app.ui.components.Emojis
import com.pythonacademy.app.ui.components.autoClose
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class EditorToolsTest {
    private fun typed(before: String, cursor: Int, ch: Char): Pair<TextFieldValue, TextFieldValue> {
        val old = TextFieldValue(before, TextRange(cursor))
        val new = TextFieldValue(before.substring(0, cursor) + ch + before.substring(cursor), TextRange(cursor + 1))
        return old to new
    }

    @Test fun closesBracketsAndQuotes() {
        val (o, n) = typed("print", 5, '(')
        val r = autoClose(o, n)
        assertEquals("print()", r.text); assertEquals(TextRange(6), r.selection)
        val (o2, n2) = typed("x = ", 4, '"')
        assertEquals("x = \"\"", autoClose(o2, n2).text)
    }

    @Test fun stepsOverExistingClosingBracket() {
        val (o, n) = typed("print()", 6, ')')
        val r = autoClose(o, n)
        assertEquals("print()", r.text); assertEquals(TextRange(7), r.selection)
    }

    @Test fun doesNotCloseBeforeWordOrAfterLetterQuote() {
        val (o, n) = typed("x", 0, '(')
        assertEquals("(x", autoClose(o, n).text)
        val (o2, n2) = typed("it", 2, '\'')
        assertEquals("it'", autoClose(o2, n2).text)
    }

    @Test fun undoRedoMergesFastTyping() {
        val h = EditHistory(mergeWindowMs = 500)
        val a = TextFieldValue("a"); val ab = TextFieldValue("ab"); val abc = TextFieldValue("abc")
        h.record(a, ab, 1000); h.record(ab, abc, 1200) // одна правка
        assertEquals("a", h.undo(abc)!!.text)
        assertFalse(h.canUndo)
        assertEquals("abc", h.redo(a)!!.text)
        h.record(abc, TextFieldValue("abcd"), 5000)
        assertFalse(h.canRedo)
    }

    @Test fun searchFindsNextMatchCyclically() {
        val v = TextFieldValue("print(x)\nPRINT(y)", TextRange(0))
        assertEquals(2, CodeSearch.matches(v.text, "print").size)
        val first = CodeSearch.next(v, "print")!!
        assertEquals(TextRange(0, 5), first.selection)
        val second = CodeSearch.next(first, "print")!!
        assertEquals(TextRange(9, 14), second.selection)
        assertEquals(TextRange(0, 5), CodeSearch.next(second, "print")!!.selection)
        assertNull(CodeSearch.next(v, "zzz"))
    }

    @Test fun emojiSplitRecognisesVariationSelector() {
        val parts = Emojis.split("Огонь 🔥 и ⚠️!")
        assertEquals(listOf("Огонь " to false, "🔥" to true, " и " to false, "⚠" to true, "!" to false), parts)
        assertTrue(Emojis.contains("✅ готово"))
        assertFalse(Emojis.contains("обычный текст ✓"))
        assertEquals("Серия под угрозой", Emojis.strip("🔥 Серия под угрозой"))
    }

    @Test fun courseSearchFindsLessonsNotesAndTasks() {
        val dir = File("src/main/assets/course")
        val course = ContentRepository.parse(File(dir, "index.json").readText()) { File(dir, it).readText() }
        val hits = CourseSearch.search(course, "срез")
        assertTrue(hits.isNotEmpty())
        assertTrue(hits.any { it.lessonId == "l2_02" })
        assertTrue(CourseSearch.search(course, "x").isEmpty())
        assertTrue(CourseSearch.search(course, "словарь get").all { h ->
            val l = course.lesson(h.lessonId)!!
            (l.title + l.summary + l.theory + l.examples.joinToString { it.title + it.code } + l.note.toString() + l.tasks.joinToString { it.title + it.prompt }).lowercase().let { "словар" in it && "get" in it }
        })
    }
}
