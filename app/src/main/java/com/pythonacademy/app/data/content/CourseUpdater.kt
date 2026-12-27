package com.pythonacademy.app.data.content

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.File

/** Итог проверки обновления курса. */
data class CourseUpdateResult(
    val installedVersion: Int,
    val remoteVersion: Int?,
    /** true — новая версия скачана, проверена и будет применена при следующем запуске. */
    val downloaded: Boolean,
    val error: String? = null,
)

/**
 * Обновление уроков без переустановки приложения.
 *
 * Курс публикуется в открытом репозитории приложения (те же JSON, что встроены в APK).
 * Если там версия новее, файлы скачиваются во временную папку, полностью разбираются
 * и проверяются, и только потом атомарно заменяют прежнее обновление. Встроенный курс
 * остаётся запасным вариантом: при любой ошибке приложение работает на нём.
 * Прогресс привязан к id уроков и задач, поэтому обновление его не теряет.
 */
class CourseUpdater(private val filesDir: File, private val client: OkHttpClient, private val baseUrl: String = BASE_URL) {
    private val json = Json { ignoreUnknownKeys = true; coerceInputValues = true }

    val updateDir: File get() = File(filesDir, DIR)

    private fun fetch(name: String): String {
        val req = Request.Builder().url(baseUrl + name).header("Accept", "application/json").build()
        client.newCall(req).execute().use { r ->
            if (!r.isSuccessful) error("HTTP ${r.code} для $name")
            val body = r.body ?: error("пустой ответ для $name")
            // Ограничение размера: испорченный или подменённый ответ не займёт всю память.
            val bytes = body.source().use { src ->
                if (src.request(MAX_FILE_BYTES + 1)) error("слишком большой файл $name")
                src.readByteArray()
            }
            return bytes.toString(Charsets.UTF_8)
        }
    }

    suspend fun check(installed: CourseIndex): CourseUpdateResult = withContext(Dispatchers.IO) {
        try {
            val indexText = fetch("index.json")
            val remote = json.decodeFromString(CourseIndex.serializer(), indexText)
            if (remote.format > SUPPORTED_FORMAT) {
                return@withContext CourseUpdateResult(installed.version, remote.version, false, "Для новой версии курса нужно обновить приложение")
            }
            val pendingVersion = readIndex(updateDir)?.version ?: 0
            if (remote.version <= maxOf(installed.version, pendingVersion)) {
                return@withContext CourseUpdateResult(installed.version, remote.version, false)
            }
            // Имена файлов приходят из сети: только «level_01.json»-подобные имена без путей,
            // иначе запись File(tmp, name) могла бы выйти за пределы папки обновления.
            remote.levels.forEach { require(isSafeFileName(it.file)) { "недопустимое имя файла курса" } }
            require(remote.levels.size <= MAX_LEVELS) { "слишком много уровней" }
            val files = remote.levels.associate { it.file to fetch(it.file) }
            // Полная проверка перед установкой: курс должен разбираться и быть непустым.
            val course = ContentRepository.parse(indexText) { files.getValue(it) }
            validate(course)
            val tmp = File(filesDir, "$DIR.tmp").apply { deleteRecursively(); mkdirs() }
            File(tmp, "index.json").writeText(indexText)
            files.forEach { (name, text) -> File(tmp, name).writeText(text) }
            val old = File(filesDir, "$DIR.old").apply { deleteRecursively() }
            if (updateDir.exists() && !updateDir.renameTo(old)) error("не удалось заменить прежнее обновление")
            if (!tmp.renameTo(updateDir)) {
                old.renameTo(updateDir)
                error("не удалось сохранить обновление")
            }
            old.deleteRecursively()
            CourseUpdateResult(installed.version, remote.version, true)
        } catch (t: Throwable) {
            CourseUpdateResult(installed.version, null, false, t.message ?: t.javaClass.simpleName)
        }
    }

    fun readIndex(dir: File): CourseIndex? = runCatching {
        json.decodeFromString(CourseIndex.serializer(), File(dir, "index.json").readText())
    }.getOrNull()

    companion object {
        const val DIR = "course_update"
        /** Версия формата JSON курса, которую понимает это приложение. */
        const val SUPPORTED_FORMAT = 1
        /** Не больше 4 МБ на файл (сейчас самый большой уровень — несколько сотен КБ). */
        const val MAX_FILE_BYTES = 4L * 1024 * 1024
        const val MAX_LEVELS = 64
        private val SAFE_NAME = Regex("^[A-Za-z0-9_-]{1,64}\\.json$")

        /** Имя файла уровня из index.json: без «/», «\», «..» и только .json. */
        fun isSafeFileName(name: String): Boolean = name != "index.json" && SAFE_NAME.matches(name)

        const val BASE_URL = "https://raw.githubusercontent.com/Kaspero8/python-academy/main/app/src/main/assets/course/"

        fun validate(course: Course) {
            require(course.levels.isNotEmpty() && course.lessons.size >= 10) { "в курсе слишком мало уроков" }
            require(course.lessons.map { it.id }.toSet().size == course.lessons.size) { "повторяются id уроков" }
            val taskIds = course.lessons.flatMap { l -> l.tasks.map { it.id } }
            require(taskIds.toSet().size == taskIds.size) { "повторяются id задач" }
        }
    }
}
