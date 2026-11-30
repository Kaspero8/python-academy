package com.pythonacademy.app

import com.pythonacademy.app.domain.AchievementStats
import com.pythonacademy.app.domain.Achievements
import com.pythonacademy.app.domain.Answers
import com.pythonacademy.app.domain.XpLevels
import com.pythonacademy.app.ui.components.SyntaxHighlighter
import com.pythonacademy.app.ui.components.TheoryParser
import com.pythonacademy.app.ui.components.Block
import com.pythonacademy.app.ui.components.autoIndent
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.input.TextFieldValue
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class GamificationTest {
    @Test fun xpLevels() {
        assertEquals(1, XpLevels.of(0).level)
        assertEquals(1, XpLevels.of(99).level)
        assertEquals(2, XpLevels.of(100).level)
        assertEquals(3, XpLevels.of(300).level)
        val l = XpLevels.of(150)
        assertEquals(50, l.xpInLevel); assertEquals(200, l.xpForNext)
    }

    @Test fun achievements() {
        val none = AchievementStats(0, 0, 0, 0, 0, 0, 0, 0)
        assertTrue(Achievements.earned(none).isEmpty())
        val some = AchievementStats(50, 100, 7, 1, 10, 1, 1, 1000)
        val e = Achievements.earned(some)
        listOf("first_lesson", "first_task", "streak_3", "streak_7", "tasks_100", "lessons_50", "first_project", "quiz_perfect", "notes_10", "first_program", "xp_1000")
            .forEach { assertTrue(it, it in e) }
        assertFalse("streak_14" in e)
        // Все id из списка уникальны
        assertEquals(Achievements.all.size, Achievements.all.map { it.id }.toSet().size)
    }

    @Test fun answers() {
        assertTrue(Answers.matches(" 5 ", "5"))
        assertTrue(Answers.matches("Hello  world", "Hello world"))
        assertTrue(Answers.matches("'abc'", "abc"))
        assertTrue(Answers.matches("1\n2\n", "1\n2"))
        assertFalse(Answers.matches("6", "5"))
    }

    @Test fun highlighter() {
        val t = SyntaxHighlighter.tokenize("def f(x):\n    # comment\n    return \"s\" + 10")
        val kinds = t.map { it.kind }
        assertTrue(SyntaxHighlighter.Kind.KEYWORD in kinds)
        assertTrue(SyntaxHighlighter.Kind.DEF_NAME in kinds)
        assertTrue(SyntaxHighlighter.Kind.COMMENT in kinds)
        assertTrue(SyntaxHighlighter.Kind.STRING in kinds)
        assertTrue(SyntaxHighlighter.Kind.NUMBER in kinds)
    }

    @Test fun autoIndentAfterColon() {
        val old = TextFieldValue("if x:", TextRange(5))
        val new = TextFieldValue("if x:\n", TextRange(6))
        val r = autoIndent(old, new)
        assertEquals("if x:\n    ", r.text)
        assertEquals(10, r.selection.start)
    }

    @Test fun theoryParser() {
        val b = TheoryParser.parse("## Заголовок\nТекст\nещё\n- пункт\n> совет\n! ошибка\n```\nprint(1)\n```")
        assertEquals(Block.Heading("Заголовок"), b[0])
        assertEquals(Block.Paragraph("Текст ещё"), b[1])
        assertEquals(Block.Bullet("пункт"), b[2])
        assertEquals(Block.Tip("совет"), b[3])
        assertEquals(Block.Warning("ошибка"), b[4])
        assertEquals(Block.Code("print(1)"), b[5])
    }
}
