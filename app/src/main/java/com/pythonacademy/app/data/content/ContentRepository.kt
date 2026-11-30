package com.pythonacademy.app.data.content

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import java.io.File

/**
 * Загружает курс из assets/course. Курс поставляется вместе с приложением,
 * поэтому полностью доступен офлайн. Если загружено обновление курса
 * (см. [CourseUpdater]) и его версия новее встроенной, используется оно;
 * при любой ошибке чтения — встроенный курс.
 */
class ContentRepository(private val context: Context) {

    private val json = Json { ignoreUnknownKeys = true; coerceInputValues = true }
    private val mutex = Mutex()
    @Volatile private var cache: Course? = null

    suspend fun course(): Course = cache ?: mutex.withLock {
        cache ?: withContext(Dispatchers.IO) { load() }.also { cache = it }
    }

    @Volatile var loadedVersion: Int = 0
        private set
    @Volatile var fromUpdate: Boolean = false
        private set

    private fun read(name: String): String =
        context.assets.open("course/$name").bufferedReader(Charsets.UTF_8).use { it.readText() }

    fun bundledIndex(): CourseIndex = json.decodeFromString(CourseIndex.serializer(), read("index.json"))

    private fun load(): Course {
        val bundled = bundledIndex()
        val dir = File(context.filesDir, CourseUpdater.DIR)
        val updated = runCatching {
            val indexText = File(dir, "index.json").readText()
            val idx = json.decodeFromString(CourseIndex.serializer(), indexText)
            if (idx.version <= bundled.version || idx.format > CourseUpdater.SUPPORTED_FORMAT) null
            else parse(indexText) { File(dir, it).readText() }.also { CourseUpdater.validate(it) } to idx.version
        }.getOrNull()
        if (updated != null) {
            loadedVersion = updated.second
            fromUpdate = true
            return updated.first
        }
        loadedVersion = bundled.version
        fromUpdate = false
        return Course(bundled.levels.map { json.decodeFromString(Level.serializer(), read(it.file)) })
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
