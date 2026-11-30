package com.pythonacademy.app.domain

import com.pythonacademy.app.data.content.ContentRepository
import com.pythonacademy.app.data.content.Course
import com.pythonacademy.app.data.content.PracticeTask
import com.pythonacademy.app.data.content.QuizQuestion
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.data.db.DailyEntity
import kotlin.random.Random

data class DailyQuestion(
    val day: Long,
    val lessonTitle: String,
    val question: QuizQuestion,
    /** Варианты в порядке показа (A, B, C) с исходными индексами. */
    val options: List<Pair<Int, String>>,
    val chosen: Int?,
    val correct: Boolean?,
) {
    val answered get() = chosen != null
    val correctPosition get() = options.indexOfFirst { it.first == question.correct }
}

data class DailyState(val question: DailyQuestion, val task: PracticeTask, val taskLessonTitle: String, val taskSolved: Boolean)

/**
 * Вопрос дня (для виджета и главного экрана) и задание дня.
 * Выбор детерминирован по дате и фиксируется в базе, поэтому
 * в приложении и на виджете всегда одно и то же.
 */
class DailyRepository(
    private val db: AppDatabase,
    private val content: ContentRepository,
    private val progress: ProgressRepository,
) {
    suspend fun today(): DailyState {
        val course = content.course()
        val day = progress.clock.today()
        val entity = db.daily().get(day) ?: create(course, day).also { db.daily().insertIfAbsent(it) }.let { db.daily().get(day) ?: it }
        return toState(course, entity)
    }

    suspend fun answer(position: Int): DailyState {
        val course = content.course()
        val state = today()
        val q = state.question
        if (!q.answered && position in q.options.indices) {
            val original = q.options[position].first
            val ok = original == q.question.correct
            db.daily().get(q.day)?.let { db.daily().upsert(it.copy(chosenOption = original, answeredCorrectly = ok)) }
            progress.recordDailyQuestion(q.day, ok)
        }
        return toState(course, db.daily().get(q.day)!!)
    }

    private suspend fun create(course: Course, day: Long): DailyEntity {
        val s = progress.snapshot()
        val rnd = Random(day * 7919 + 17)
        val idx = course.indexOf(s.currentLesson.id).coerceAtLeast(0)
        // Вопросы из пройденных уроков и текущего (минимум первые 3 урока).
        val upto = course.lessons.take(maxOf(idx + 1, 3))
        val pool = upto.flatMap { l -> l.quiz.withIndex().filter { !it.value.isText && it.value.options.size >= 2 }.map { l.id to it.index } }
        val (lessonId, qIndex) = pool[rnd.nextInt(pool.size)]
        val question = course.lesson(lessonId)!!.quiz[qIndex]
        val distractors = question.options.indices.filter { it != question.correct }.shuffled(rnd).take(2)
        val order = (distractors + question.correct).shuffled(rnd)

        val solvedIds = s.tasks.values.filter { it.solved }.map { it.taskId }.toSet()
        val taskLessons = upto
        val candidates = taskLessons.flatMap { it.tasks }.filter { it.id !in solvedIds && !it.isPredict }
            .ifEmpty { taskLessons.flatMap { it.tasks }.filter { it.id !in solvedIds } }
            .ifEmpty { course.lessons.flatMap { it.tasks }.filter { it.id !in solvedIds } }
            .ifEmpty { course.lessons.flatMap { it.tasks } }
        // Предпочитаем лёгкие и средние задачи из последних уроков.
        val preferred = candidates.filter { it.difficulty != "hard" }.takeLast(12).ifEmpty { candidates.takeLast(12) }
        val task = preferred[rnd.nextInt(preferred.size)]
        return DailyEntity(day, lessonId, qIndex, order.joinToString(","), taskId = task.id)
    }

    private fun toState(course: Course, e: DailyEntity): DailyState {
        val lesson = course.lesson(e.questionLessonId) ?: course.lessons.first()
        val question = lesson.quiz.getOrNull(e.questionIndex) ?: lesson.quiz.first()
        val order = e.optionOrder.split(",").mapNotNull { it.toIntOrNull() }.filter { it in question.options.indices }
        val task = course.task(e.taskId) ?: course.lessons.first().tasks.first()
        return DailyState(
            DailyQuestion(e.day, lesson.title, question, order.map { it to question.options[it] }, e.chosenOption, e.answeredCorrectly),
            task, course.lessonOfTask(task.id)?.title ?: "", e.taskSolved,
        )
    }
}
