package com.pythonacademy.app

import com.pythonacademy.app.data.content.ContentRepository
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Проверяет, что встроенный курс читается теми же моделями, что и в приложении. */
class ContentTest {
    private val dir = listOf("src/main/assets/course", "app/src/main/assets/course").map(::File).first { it.exists() }
    private val course = ContentRepository.parse(File(dir, "index.json").readText()) { File(dir, it).readText() }

    @Test fun structure() {
        assertEquals(6, course.levels.size)
        assertTrue(course.lessons.size >= 60)
        assertEquals(course.lessons.size, course.lessons.map { it.id }.toSet().size)
        val taskIds = course.lessons.flatMap { l -> l.tasks.map { it.id } }
        assertEquals(taskIds.size, taskIds.toSet().size)
        course.lessons.forEach { l ->
            assertTrue("${l.id}: задач 5–10", l.tasks.size in 5..10)
            if (l.isProject) assertEquals("${l.id}: проект из 8 шагов", 8, l.tasks.size)
            assertTrue("${l.id}: тест", l.quiz.isNotEmpty())
            assertTrue("${l.id}: теория", l.theory.length > 200)
            assertTrue("${l.id}: конспект", l.note.definition.isNotBlank())
            assertTrue("${l.id}: уровень", l.levelId in 1..6)
            l.tasks.forEach { t ->
                assertTrue("${t.id}: тесты", t.tests.isNotEmpty())
                assertTrue("${t.id}: подсказки", t.hints.isNotEmpty())
                if (t.isPredict) assertTrue(t.answer != null)
            }
            l.quiz.forEach { q -> if (!q.isText) assertTrue("${l.id}: correct", q.correct in q.options.indices) }
        }
        assertTrue(course.lessons.filter { it.levelId == 6 }.all { it.isProject })
    }

    /** Версия курса 2: в каждом уроке уровней 1–5 есть задача «Допиши код» с пропусками ___. */
    @Test fun completeTasksEverywhere() {
        course.lessons.filter { it.levelId <= 5 }.forEach { l ->
            val c = l.tasks.filter { it.kind == "complete" }
            assertTrue("${l.id}: нет задачи «Допиши код»", c.isNotEmpty())
            c.forEach { t -> assertTrue("${t.id}: заготовка", t.starter.isNotBlank()) }
        }
        assertTrue(Regex("\\\"version\\\":\\s*(\\d+)").find(File(dir, "index.json").readText())!!.groupValues[1].toInt() >= 2)
    }

    @Test fun difficultyMix() {
        course.lessons.forEach { l ->
            val d = l.tasks.map { it.difficulty }.toSet()
            assertTrue("${l.id}: есть лёгкие", "easy" in d)
        }
    }
}
