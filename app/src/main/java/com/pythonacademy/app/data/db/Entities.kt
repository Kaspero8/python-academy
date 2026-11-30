package com.pythonacademy.app.data.db

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey
import kotlinx.serialization.Serializable

@Serializable
@Entity(tableName = "lesson_progress")
data class LessonProgressEntity(
    @PrimaryKey val lessonId: String,
    val levelId: Int,
    val theoryRead: Boolean = false,
    val completed: Boolean = false,
    val completedAt: Long? = null,
    val bestQuizPercent: Int = 0,
    val lastOpenedAt: Long = 0,
)

@Serializable
@Entity(tableName = "task_progress", indices = [Index("lessonId")])
data class TaskProgressEntity(
    @PrimaryKey val taskId: String,
    val lessonId: String,
    val attempts: Int = 0,
    val solved: Boolean = false,
    val solvedAt: Long? = null,
    val lastCode: String = "",
    val hintsShown: Int = 0,
    val solutionShown: Boolean = false,
)

/** Статус переписывания конспекта: 0 — не начат, 1 — переписывается, 2 — переписан. */
@Serializable
@Entity(tableName = "note_progress")
data class NoteProgressEntity(
    @PrimaryKey val lessonId: String,
    val levelId: Int,
    val status: Int = 0,
    val startedAt: Long? = null,
    val rewrittenAt: Long? = null,
)

@Serializable
@Entity(tableName = "quiz_results", indices = [Index("lessonId")])
data class QuizResultEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val lessonId: String,
    val correct: Int,
    val total: Int,
    val takenAt: Long,
    /** JSON-массив выбранных ответов (индекс варианта или текст). */
    val answersJson: String,
)

/**
 * Каждое полезное действие записывается один раз с уникальным ключом
 * (например, "task:l1_02_t3"). Это исключает повторное начисление XP и
 * двойной учёт одного действия в серии.
 */
@Serializable
@Entity(tableName = "activity_events", indices = [Index(value = ["eventKey"], unique = true), Index("day")])
data class ActivityEventEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val eventKey: String,
    val type: String,
    /** Номер дня (LocalDate.toEpochDay) по доверенному времени. */
    val day: Long,
    val timestamp: Long,
    val xp: Int,
    /** Засчитывается ли действие в серию (урок, задача, тест, задание дня). */
    val countsForStreak: Boolean,
)

@Serializable
@Entity(tableName = "day_stats")
data class DayStatsEntity(
    @PrimaryKey val day: Long,
    val studySeconds: Long = 0,
    val lessons: Int = 0,
    val tasks: Int = 0,
    val quizzes: Int = 0,
    val dailyTasks: Int = 0,
    val notes: Int = 0,
    val xp: Int = 0,
    /** День сохранён «заморозкой» серии. */
    val frozen: Boolean = false,
) {
    val active: Boolean get() = lessons + tasks + quizzes + dailyTasks > 0
}

@Serializable
@Entity(tableName = "achievements")
data class AchievementEntity(
    @PrimaryKey val id: String,
    val unlockedAt: Long,
)

@Serializable
@Entity(tableName = "saved_programs")
data class SavedProgramEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val title: String,
    val code: String,
    val stdin: String = "",
    val createdAt: Long,
    val updatedAt: Long,
)

/** Вопрос и задание дня. Фиксируются при первом обращении за день. */
@Serializable
@Entity(tableName = "daily")
data class DailyEntity(
    @PrimaryKey val day: Long,
    val questionLessonId: String,
    val questionIndex: Int,
    /** Порядок показа вариантов: индексы исходных вариантов через запятую (A, B, C). */
    val optionOrder: String,
    val chosenOption: Int? = null,
    val answeredCorrectly: Boolean? = null,
    val taskId: String,
    val taskSolved: Boolean = false,
)

/** Простое хранилище счётчиков (заморозки, доверенное время и т.п.). */
@Serializable
@Entity(tableName = "meta")
data class MetaEntity(
    @PrimaryKey val key: String,
    val value: String,
)

/** Дополнительные материалы, полученные при синхронизации. */
@Serializable
@Entity(tableName = "resources")
data class ResourceEntity(
    @PrimaryKey val url: String,
    val title: String,
    val section: String,
    val sourceName: String,
    val license: String,
    val fetchedAt: Long,
)

/**
 * Элемент интервального повторения: вопрос теста с ошибкой или задача,
 * решённая с подсказкой решения. Возвращается через 1, 3 и 7 дней.
 */
@Serializable
@Entity(tableName = "review_items", indices = [Index("dueDay")])
data class ReviewItemEntity(
    /** "quiz:<lessonId>:<номер вопроса>" или "task:<taskId>". */
    @PrimaryKey val key: String,
    /** "quiz" или "task". */
    val kind: String,
    val lessonId: String,
    /** Для задачи — id задачи, для вопроса — номер вопроса в тесте урока. */
    val ref: String,
    /** 0 — повтор через 1 день, 1 — через 3 дня, 2 — через 7 дней. */
    val stage: Int = 0,
    val dueDay: Long,
    val createdAt: Long,
    val lastReviewedDay: Long? = null,
    val done: Boolean = false,
)
