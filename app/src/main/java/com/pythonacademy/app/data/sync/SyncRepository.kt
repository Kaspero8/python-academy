package com.pythonacademy.app.data.sync

import com.pythonacademy.app.BuildConfig
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.data.db.MetaEntity
import com.pythonacademy.app.data.db.ResourceEntity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import com.pythonacademy.app.data.content.ContentRepository
import com.pythonacademy.app.data.content.CourseUpdateResult
import com.pythonacademy.app.data.content.CourseUpdater
import java.io.File
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import retrofit2.http.GET
import retrofit2.http.Path
import retrofit2.http.Query
import java.util.concurrent.TimeUnit

@Serializable
data class GitHubItem(
    val name: String,
    val path: String,
    val type: String,
    @SerialName("html_url") val htmlUrl: String? = null,
)

@Serializable
data class PythonCycle(
    val cycle: String,
    val latest: String = "",
    val eol: kotlinx.serialization.json.JsonElement? = null,
    val releaseDate: String = "",
)

interface GitHubApi {
    /** Публичный REST API GitHub, ключ не требуется. */
    @GET("repos/{owner}/{repo}/contents/{path}")
    suspend fun contents(
        @Path("owner") owner: String,
        @Path("repo") repo: String,
        @Path("path", encoded = true) path: String,
        @Query("ref") ref: String = "main",
    ): List<GitHubItem>
}

interface EndOfLifeApi {
    @GET("api/python.json")
    suspend fun python(): List<PythonCycle>
}

data class SyncReport(
    val added: Int,
    val errors: List<String>,
    val latestPython: String?,
    val course: CourseUpdateResult? = null,
)

/**
 * Синхронизация дополнительных материалов из открытых источников.
 * Основной курс встроен в приложение и работает офлайн; синхронизация лишь
 * добавляет актуальный список разделов официальной документации со ссылками
 * на оригинал. Если сеть недоступна, используется сохранённый список и встроенный каталог.
 */
class SyncRepository(private val db: AppDatabase, private val content: ContentRepository, filesDir: File) {
    private val json = Json { ignoreUnknownKeys = true }
    private val client = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(20, TimeUnit.SECONDS)
        .addInterceptor { chain ->
            chain.proceed(
                chain.request().newBuilder()
                    .header("User-Agent", "PythonAcademy-Android/${BuildConfig.VERSION_NAME}")
                    .header("Accept", "application/json")
                    .build(),
            )
        }
        .build()

    private val github: GitHubApi = Retrofit.Builder()
        .baseUrl("https://api.github.com/")
        .client(client)
        .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
        .build().create(GitHubApi::class.java)

    private val eol: EndOfLifeApi = Retrofit.Builder()
        .baseUrl("https://endoflife.date/")
        .client(client)
        .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
        .build().create(EndOfLifeApi::class.java)

    private val courseUpdater by lazy { CourseUpdater(filesDir, client) }

    fun observe() = db.resources().observeAll()
    fun observeCoursePending() = db.meta().observe(KEY_COURSE_PENDING)
    fun observeLastSync() = db.meta().observe(KEY_LAST_SYNC)
    fun observeLatestPython() = db.meta().observe(KEY_LATEST_PY)

    /** Встроенный каталог (доступен сразу и без сети). */
    suspend fun ensureBuiltIn() = withContext(Dispatchers.IO) {
        db.resources().insertAll(BUILT_IN.map { (section, title, url) ->
            val license = if (section == "Инструменты") "Материалы принадлежат их авторам; открывается оригинал на сайте источника" else DOCS_LICENSE
            ResourceEntity(url, title, section, SOURCE_BUILTIN, license, 0)
        })
    }

    suspend fun sync(now: Long): SyncReport = withContext(Dispatchers.IO) {
        val errors = mutableListOf<String>()
        var added = 0
        for ((dir, section) in listOf("Doc/tutorial" to "Учебник Python (docs.python.org)", "Doc/howto" to "Руководства HOWTO (docs.python.org)")) {
            try {
                val items = github.contents("python", "cpython", dir)
                    .filter { it.type == "file" && it.name.endsWith(".rst") && it.name != "index.rst" }
                val base = dir.substringAfter("Doc/")
                val rows = items.map { item ->
                    val page = item.name.removeSuffix(".rst")
                    ResourceEntity(
                        url = "https://docs.python.org/3/$base/$page.html",
                        title = TITLES[page] ?: page.replace('_', ' ').replaceFirstChar { it.uppercase() },
                        section = section,
                        sourceName = SOURCE_GITHUB + ":" + dir,
                        license = DOCS_LICENSE,
                        fetchedAt = now,
                    )
                }
                if (rows.isNotEmpty()) {
                    db.resources().deleteSource(SOURCE_GITHUB + ":" + dir)
                    db.resources().insertAll(rows)
                    added += rows.size
                }
            } catch (t: Throwable) {
                errors += "GitHub ($dir): ${t.message ?: t.javaClass.simpleName}"
            }
        }
        var latest: String? = null
        try {
            val cycles = eol.python()
            latest = cycles.firstOrNull()?.latest?.takeIf { it.isNotBlank() }
            latest?.let { db.meta().put(MetaEntity(KEY_LATEST_PY, it)) }
        } catch (t: Throwable) {
            errors += "endoflife.date: ${t.message ?: t.javaClass.simpleName}"
        }
        // Новые и исправленные уроки из репозитория приложения.
        val installed = content.course().let { content.bundledIndex().copy(version = content.loadedVersion) }
        val course = courseUpdater.check(installed)
        course.error?.let { errors += "обновление курса: $it" }
        if (course.downloaded) db.meta().put(MetaEntity(KEY_COURSE_PENDING, course.remoteVersion.toString()))
        if (added > 0 || latest != null) db.meta().put(MetaEntity(KEY_LAST_SYNC, now.toString()))
        SyncReport(added, errors, latest, course)
    }

    companion object {
        const val KEY_LAST_SYNC = "sync_last"
        const val KEY_LATEST_PY = "sync_latest_python"
        const val KEY_COURSE_PENDING = "course_update_pending"
        const val SOURCE_BUILTIN = "builtin"
        const val SOURCE_GITHUB = "github"
        const val DOCS_LICENSE = "© Python Software Foundation. Документация Python, лицензия PSF. Открывается оригинал на docs.python.org"

        val BUILT_IN = listOf(
            Triple("Официальные материалы", "Учебник Python (The Python Tutorial)", "https://docs.python.org/3/tutorial/index.html"),
            Triple("Официальные материалы", "Встроенные функции", "https://docs.python.org/3/library/functions.html"),
            Triple("Официальные материалы", "Встроенные типы", "https://docs.python.org/3/library/stdtypes.html"),
            Triple("Официальные материалы", "Справочник стандартной библиотеки", "https://docs.python.org/3/library/index.html"),
            Triple("Официальные материалы", "Встроенные исключения", "https://docs.python.org/3/library/exceptions.html"),
            Triple("Официальные материалы", "Глоссарий", "https://docs.python.org/3/glossary.html"),
            Triple("Официальные материалы", "PEP 8 — стиль кода", "https://peps.python.org/pep-0008/"),
            Triple("Официальные материалы", "venv — виртуальные окружения", "https://docs.python.org/3/library/venv.html"),
            Triple("Официальные материалы", "Установка пакетов (Python Packaging User Guide)", "https://packaging.python.org/en/latest/tutorials/installing-packages/"),
            Triple("Официальные материалы", "sqlite3", "https://docs.python.org/3/library/sqlite3.html"),
            Triple("Официальные материалы", "json", "https://docs.python.org/3/library/json.html"),
            Triple("Официальные материалы", "unittest", "https://docs.python.org/3/library/unittest.html"),
            Triple("Инструменты", "Pro Git (книга, CC BY-NC-SA 3.0)", "https://git-scm.com/book/ru/v2"),
            Triple("Инструменты", "Документация GitHub", "https://docs.github.com/ru"),
            Triple("Инструменты", "Telegram Bot API", "https://core.telegram.org/bots/api"),
            Triple("Инструменты", "Frankfurter — открытый API курсов валют", "https://frankfurter.dev/"),
        )

        val TITLES = mapOf(
            "appetite" to "Разжигаем аппетит", "interpreter" to "Интерпретатор Python",
            "introduction" to "Неформальное введение", "controlflow" to "Управление потоком выполнения",
            "datastructures" to "Структуры данных", "modules" to "Модули", "inputoutput" to "Ввод и вывод",
            "errors" to "Ошибки и исключения", "classes" to "Классы", "stdlib" to "Обзор стандартной библиотеки",
            "stdlib2" to "Стандартная библиотека, часть 2", "venv" to "Виртуальные окружения и пакеты",
            "whatnow" to "Что дальше?", "interactive" to "Интерактивный режим", "floatingpoint" to "Числа с плавающей точкой",
            "appendix" to "Приложение", "sorting" to "Сортировка", "regex" to "Регулярные выражения",
            "logging" to "Логирование", "logging-cookbook" to "Логирование: рецепты", "unicode" to "Unicode",
            "urllib2" to "Загрузка из интернета (urllib)", "argparse" to "Аргументы командной строки (argparse)",
            "descriptor" to "Дескрипторы", "enum" to "Перечисления (enum)", "functional" to "Функциональное программирование",
            "ipaddress" to "IP-адреса", "sockets" to "Сокеты", "annotations" to "Аннотации",
            "pyporting" to "Перенос кода на Python 3", "clinic" to "Argument Clinic", "curses" to "Curses",
            "mro" to "Порядок разрешения методов (MRO)", "free-threading-python" to "Python без GIL",
        )
    }
}
