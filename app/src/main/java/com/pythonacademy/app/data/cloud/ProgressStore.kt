package com.pythonacademy.app.data.cloud

import androidx.room.withTransaction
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
import com.pythonacademy.app.domain.ProgressRepository
import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.builtins.MapSerializer
import kotlinx.serialization.builtins.serializer
import kotlinx.serialization.json.Json

/** Переводит прогресс из базы в общий документ и обратно. */
class ProgressStore(private val db: AppDatabase) {
    private val answers = ListSerializer(String.serializer())
    private val deletedMap = MapSerializer(Long.serializer(), Long.serializer())

    suspend fun read(name: String): ProgressDoc = db.withTransaction {
        ProgressDoc(
            resetAt = db.meta().get(KEY_RESET)?.toLongOrNull() ?: 0,
            name = name,
            freezes = db.meta().get(ProgressRepository.KEY_FREEZES)?.toIntOrNull() ?: ProgressRepository.INITIAL_FREEZES,
            lessons = db.lessons().all().associate {
                it.lessonId to ProgressDoc.Lesson(it.levelId, it.theoryRead, it.completed, it.completedAt, it.bestQuizPercent, it.lastOpenedAt)
            },
            tasks = db.tasks().all().associate {
                it.taskId to ProgressDoc.Task(it.lessonId, it.attempts, it.solved, it.solvedAt, it.lastCode, it.hintsShown, it.solutionShown)
            },
            notes = db.notes().all().associate { it.lessonId to ProgressDoc.Note(it.levelId, it.status, it.startedAt, it.rewrittenAt) },
            events = db.events().all().associate { it.eventKey to ProgressDoc.Event(it.type, it.day, it.timestamp, it.xp, it.countsForStreak) },
            quizzes = db.quizzes().all().associate { q ->
                quizKey(q) to ProgressDoc.Quiz(q.correct, q.total, runCatching { Json.decodeFromString(answers, q.answersJson) }.getOrDefault(emptyList()))
            },
            achievements = db.achievements().all().associate { it.id to it.unlockedAt },
            reviews = db.reviews().all().associate {
                it.key to ProgressDoc.Review(it.kind, it.lessonId, it.ref, it.stage, it.dueDay, it.createdAt, it.lastReviewedDay, it.done)
            },
            daily = db.daily().all().associate {
                it.day to ProgressDoc.Daily(
                    it.questionLessonId, it.questionIndex, it.optionOrder.split(",").mapNotNull(String::toIntOrNull),
                    it.chosenOption, it.answeredCorrectly, it.taskId, it.taskSolved,
                )
            },
            days = db.days().all().associate {
                it.day to ProgressDoc.Day(it.lessons, it.tasks, it.quizzes, it.dailyTasks, it.notes, it.xp, it.studySeconds, it.frozen)
            },
            programs = db.programs().all().associate { it.createdAt to ProgressDoc.Program(it.title, it.code, it.stdin, it.updatedAt) },
            deletedPrograms = deleted(),
        )
    }

    /** Заменяет прогресс в базе документом. Имя хранится в настройках, его сохраняет вызывающий. */
    suspend fun write(doc: ProgressDoc) = db.withTransaction {
        // Номера попыток и программ сохраняем: их помнят открытые экраны.
        val quizIds = db.quizzes().all().associate { quizKey(it) to it.id }
        val programIds = db.programs().all().associate { it.createdAt to it.id }
        db.lessons().clear()
        db.lessons().insertAll(doc.lessons.map { (id, x) -> LessonProgressEntity(id, x.levelId, x.theoryRead, x.completed, x.completedAt, x.bestQuizPercent, x.lastOpenedAt) })
        db.tasks().clear()
        db.tasks().insertAll(doc.tasks.map { (id, x) -> TaskProgressEntity(id, x.lessonId, x.attempts, x.solved, x.solvedAt, x.lastCode, x.hintsShown, x.solutionShown) })
        db.notes().clear()
        db.notes().insertAll(doc.notes.map { (id, x) -> NoteProgressEntity(id, x.levelId, x.status, x.startedAt, x.rewrittenAt) })
        db.events().clear()
        db.events().insertAll(doc.events.map { (key, x) -> ActivityEventEntity(0, key, x.type, x.day, x.ts, x.xp, x.streak) })
        db.quizzes().clear()
        db.quizzes().insertAll(
            doc.quizzes.map { (key, x) ->
                QuizResultEntity(quizIds[key] ?: 0, key.substringBeforeLast('|'), x.correct, x.total, key.substringAfterLast('|').toLong(), Json.encodeToString(answers, x.answers))
            },
        )
        db.achievements().clear()
        db.achievements().insertAll(doc.achievements.map { (id, at) -> AchievementEntity(id, at) })
        db.reviews().clear()
        db.reviews().insertAll(doc.reviews.map { (key, x) -> ReviewItemEntity(key, x.kind, x.lessonId, x.ref, x.stage, x.dueDay, x.createdAt, x.lastReviewedDay, x.done) })
        db.daily().clear()
        db.daily().insertAll(doc.daily.map { (day, x) -> DailyEntity(day, x.questionLessonId, x.questionIndex, x.order.joinToString(","), x.chosen, x.correct, x.taskId, x.taskSolved) })
        db.days().clear()
        db.days().insertAll(doc.days.map { (day, x) -> DayStatsEntity(day, x.studySeconds, x.lessons, x.tasks, x.quizzes, x.dailyTasks, x.notes, x.xp, x.frozen) })
        db.programs().clear()
        db.programs().insertAll(doc.programs.map { (at, x) -> SavedProgramEntity(programIds[at] ?: 0, x.title, x.code, x.stdin, at, x.updatedAt) })
        db.meta().insertAll(
            listOf(
                MetaEntity(ProgressRepository.KEY_FREEZES, doc.freezes.toString()),
                MetaEntity(KEY_RESET, doc.resetAt.toString()),
                MetaEntity(KEY_DELETED, Json.encodeToString(deletedMap, doc.deletedPrograms)),
            ),
        )
    }

    private suspend fun deleted(): Map<Long, Long> =
        db.meta().get(KEY_DELETED)?.let { runCatching { Json.decodeFromString(deletedMap, it) }.getOrNull() }.orEmpty()

    /**
     * Вызывается после восстановления из файла: человек сделал это сознательно, поэтому прежнее
     * удаление программ не должно стереть их при следующей синхронизации.
     */
    suspend fun keepRestored(now: Long) {
        val deleted = deleted()
        db.programs().insertAll(db.programs().all().filter { it.createdAt in deleted }.map { it.copy(updatedAt = now) })
        db.meta().put(MetaEntity(KEY_REV, ""))
    }

    private fun quizKey(q: QuizResultEntity) = "${q.lessonId}|${q.takenAt}"

    companion object {
        /** Служебные записи синхронизации в таблице meta. В резервную копию не попадают. */
        const val PREFIX = "gsync_"
        const val KEY_RESET = "gsync_reset_at"
        const val KEY_DELETED = "gsync_deleted_programs"
        const val KEY_EMAIL = "gsync_email"
        const val KEY_ACCOUNT = "gsync_account"
        /** Метка последней синхронизации: по ней видно, подходит ли сохранённый документ к этой базе. */
        const val KEY_REV = "gsync_rev"
    }
}
