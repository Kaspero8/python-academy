package com.pythonacademy.app.data.backup

import android.content.Context
import android.net.Uri
import androidx.room.withTransaction
import com.pythonacademy.app.data.cloud.ProgressStore
import com.pythonacademy.app.data.db.AchievementEntity
import com.pythonacademy.app.data.db.ActivityEventEntity
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.data.db.DailyEntity
import com.pythonacademy.app.data.db.DayStatsEntity
import com.pythonacademy.app.data.db.LessonProgressEntity
import com.pythonacademy.app.data.db.MetaEntity
import com.pythonacademy.app.data.db.NoteProgressEntity
import com.pythonacademy.app.data.db.QuizResultEntity
import com.pythonacademy.app.data.db.ReviewItemEntity
import com.pythonacademy.app.data.db.SavedProgramEntity
import com.pythonacademy.app.data.db.TaskProgressEntity
import com.pythonacademy.app.data.settings.SettingsRepository
import com.pythonacademy.app.data.settings.UserSettings
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
data class Backup(
    val format: String = "python-academy-backup",
    val version: Int = 2,
    val createdAt: Long,
    val settings: UserSettings,
    val lessons: List<LessonProgressEntity>,
    val tasks: List<TaskProgressEntity>,
    val notes: List<NoteProgressEntity>,
    val quizzes: List<QuizResultEntity>,
    val events: List<ActivityEventEntity>,
    val days: List<DayStatsEntity>,
    val achievements: List<AchievementEntity>,
    val programs: List<SavedProgramEntity>,
    val daily: List<DailyEntity>,
    val meta: List<MetaEntity>,
    /** С версии 2 (приложение 1.1.0). В старых копиях отсутствует. */
    val reviews: List<ReviewItemEntity> = emptyList(),
)

/** Резервная копия прогресса в JSON-файл (через системный выбор файла — без разрешений на хранилище). */
class BackupManager(private val context: Context, private val db: AppDatabase, private val settings: SettingsRepository) {
    private val json = Json { ignoreUnknownKeys = true; prettyPrint = false; encodeDefaults = true }

    private fun isDeviceOnly(m: MetaEntity) = m.key.startsWith("clock_") || m.key.startsWith(ProgressStore.PREFIX)

    suspend fun createJson(now: Long): String = withContext(Dispatchers.IO) {
        val b = Backup(
            createdAt = now,
            settings = settings.current(),
            lessons = db.lessons().all(), tasks = db.tasks().all(), notes = db.notes().all(),
            quizzes = db.quizzes().all(), events = db.events().all(), days = db.days().all(),
            achievements = db.achievements().all(), programs = db.programs().all(), daily = db.daily().all(),
            // Доверенное время и вход в Google не переносим: они привязаны к конкретному устройству.
            meta = db.meta().all().filter { !isDeviceOnly(it) },
            reviews = db.reviews().all(),
        )
        json.encodeToString(Backup.serializer(), b)
    }

    suspend fun export(uri: Uri, now: Long) = withContext(Dispatchers.IO) {
        val text = createJson(now)
        context.contentResolver.openOutputStream(uri, "wt")?.use { it.write(text.toByteArray(Charsets.UTF_8)) }
            ?: error("Не удалось открыть файл для записи")
    }

    suspend fun import(uri: Uri) = withContext(Dispatchers.IO) {
        val text = context.contentResolver.openInputStream(uri)?.use { it.readBytes().toString(Charsets.UTF_8) }
            ?: error("Не удалось прочитать файл")
        restore(text)
    }

    suspend fun restore(text: String) {
        val b = try {
            json.decodeFromString(Backup.serializer(), text)
        } catch (t: Throwable) {
            error("Это не файл резервной копии Python Academy")
        }
        require(b.format == "python-academy-backup") { "Неизвестный формат файла" }
        db.withTransaction {
            db.lessons().clear(); db.lessons().insertAll(b.lessons)
            db.tasks().clear(); db.tasks().insertAll(b.tasks)
            db.notes().clear(); db.notes().insertAll(b.notes)
            db.quizzes().clear(); db.quizzes().insertAll(b.quizzes)
            db.events().clear(); db.events().insertAll(b.events)
            db.days().clear(); db.days().insertAll(b.days)
            db.achievements().clear(); db.achievements().insertAll(b.achievements)
            db.programs().clear(); db.programs().insertAll(b.programs)
            db.daily().clear(); db.daily().insertAll(b.daily)
            db.reviews().clear(); db.reviews().insertAll(b.reviews)
            val own = db.meta().all().filter { isDeviceOnly(it) }
            db.meta().clear(); db.meta().insertAll(b.meta.filter { !isDeviceOnly(it) } + own)
            ProgressStore(db).keepRestored(System.currentTimeMillis())
        }
        settings.save(b.settings.copy(onboardingDone = true))
    }
}
