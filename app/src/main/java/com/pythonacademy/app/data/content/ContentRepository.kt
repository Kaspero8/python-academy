package com.pythonacademy.app.data.content

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json

/**
 * Загружает курс из assets/course. Курс поставляется вместе с приложением,
 * поэтому полностью доступен офлайн.
 */
class ContentRepository(private val context: Context) {

    private val json = Json { ignoreUnknownKeys = true; coerceInputValues = true }
    private val mutex = Mutex()
    @Volatile private var cache: Course? = null

    suspend fun course(): Course = cache ?: mutex.withLock {
        cache ?: withContext(Dispatchers.IO) { load() }.also { cache = it }
    }

    private fun read(name: String): String =
        context.assets.open("course/$name").bufferedReader(Charsets.UTF_8).use { it.readText() }

    private fun load(): Course {
        val index = json.decodeFromString(CourseIndex.serializer(), read("index.json"))
        val levels = index.levels.map { json.decodeFromString(Level.serializer(), read(it.file)) }
        return Course(levels)
    }

    companion object {
        fun parse(indexJson: String, files: (String) -> String): Course {
            val j = Json { ignoreUnknownKeys = true; coerceInputValues = true }
            val index = j.decodeFromString(CourseIndex.serializer(), indexJson)
            return Course(index.levels.map { j.decodeFromString(Level.serializer(), files(it.file)) })
        }
    }
}

class Course(val levels: List<Level>) {
    val lessons: List<Lesson> = levels.flatMap { it.lessons }
    private val lessonById = lessons.associateBy { it.id }
    private val taskIndex: Map<String, Pair<Lesson, PracticeTask>> =
        lessons.flatMap { l -> l.tasks.map { it.id to (l to it) } }.toMap()

    val totalTasks: Int = lessons.sumOf { it.tasks.size }
    val totalQuizzes: Int = lessons.count { it.quiz.isNotEmpty() }

    fun lesson(id: String): Lesson? = lessonById[id]
    fun level(id: Int): Level? = levels.firstOrNull { it.id == id }
    fun task(id: String): PracticeTask? = taskIndex[id]?.second
    fun lessonOfTask(taskId: String): Lesson? = taskIndex[taskId]?.first
    fun indexOf(lessonId: String): Int = lessons.indexOfFirst { it.id == lessonId }
    fun next(lessonId: String): Lesson? = lessons.getOrNull(indexOf(lessonId) + 1)
}
