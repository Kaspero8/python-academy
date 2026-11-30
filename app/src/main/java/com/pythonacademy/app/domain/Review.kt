package com.pythonacademy.app.domain

import com.pythonacademy.app.data.db.ReviewItemEntity

/**
 * Интервальное повторение: ошибка возвращается через 1 день, затем через 3 и через 7.
 * Неверный ответ при повторении начинает цикл заново. После трёх верных повторений
 * элемент считается выученным.
 */
object Spaced {
    val INTERVALS = listOf(1L, 3L, 7L)

    fun quizKey(lessonId: String, index: Int) = "quiz:$lessonId:$index"
    fun taskKey(taskId: String) = "task:$taskId"

    /** Новая ошибка (или повторная ошибка по уже выученному) — повтор завтра. */
    fun added(existing: ReviewItemEntity?, key: String, kind: String, lessonId: String, ref: String, today: Long, now: Long) =
        (existing ?: ReviewItemEntity(key, kind, lessonId, ref, dueDay = today + INTERVALS[0], createdAt = now))
            .copy(stage = 0, dueDay = today + INTERVALS[0], done = false)

    fun answered(item: ReviewItemEntity, correct: Boolean, today: Long): ReviewItemEntity =
        if (!correct) {
            item.copy(stage = 0, dueDay = today + INTERVALS[0], lastReviewedDay = today, done = false)
        } else {
            val next = item.stage + 1
            if (next >= INTERVALS.size) item.copy(stage = next, lastReviewedDay = today, done = true)
            else item.copy(stage = next, dueDay = today + INTERVALS[next], lastReviewedDay = today)
        }

    fun isDue(item: ReviewItemEntity, today: Long) = !item.done && item.dueDay <= today

    fun stageLabel(stage: Int) = when (stage) {
        0 -> "первое повторение"
        1 -> "второе повторение"
        else -> "последнее повторение"
    }
}
