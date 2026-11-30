package com.pythonacademy.app.domain

import androidx.room.withTransaction
import com.pythonacademy.app.data.content.ContentRepository
import com.pythonacademy.app.data.content.Course
import com.pythonacademy.app.data.content.Lesson
import com.pythonacademy.app.data.db.AchievementEntity
import com.pythonacademy.app.data.db.ActivityEventEntity
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.data.db.DayStatsEntity
import com.pythonacademy.app.data.db.LessonProgressEntity
import com.pythonacademy.app.data.db.MetaEntity
import com.pythonacademy.app.data.db.NoteProgressEntity
import com.pythonacademy.app.data.db.QuizResultEntity
import com.pythonacademy.app.data.db.ReviewItemEntity
import com.pythonacademy.app.data.db.TaskProgressEntity
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.map

/** Что произошло в результате действия — для всплывающих сообщений. */
data class Reward(
    val xp: Int = 0,
    val newAchievements: List<AchievementDef> = emptyList(),
    val streakMilestone: Int? = null,
    val lessonCompleted: Boolean = false,
    val dailyTaskDone: Boolean = false,
) {
    val isEmpty get() = xp == 0 && newAchievements.isEmpty() && streakMilestone == null && !lessonCompleted
    operator fun plus(o: Reward) = Reward(
        xp + o.xp, newAchievements + o.newAchievements, o.streakMilestone ?: streakMilestone,
        lessonCompleted || o.lessonCompleted, dailyTaskDone || o.dailyTaskDone,
    )
}

data class Summary(
    val course: Course,
    val lessons: Map<String, LessonProgressEntity>,
    val tasks: Map<String, TaskProgressEntity>,
    val notes: Map<String, NoteProgressEntity>,
    val days: List<DayStatsEntity>,
    val totalXp: Int,
    val today: Long,
    val freezes: Int,
) {
    val lessonsCompleted = lessons.values.count { it.completed }
    val tasksSolved = tasks.values.count { it.solved }
    val quizzesPassed = lessons.values.count { it.bestQuizPercent >= Xp.PASS_PERCENT }
    val notesRewritten = notes.values.count { it.status == 2 }
    val totalSeconds = days.sumOf { it.studySeconds }
    val todayStats = days.firstOrNull { it.day == today } ?: DayStatsEntity(today)
    val streak: StreakInfo = StreakCalculator.compute(
        days.filter { it.active }.map { it.day }.toSet(), days.filter { it.frozen }.map { it.day }.toSet(), today,
    )
    val xpLevel = XpLevels.of(totalXp)

    /** Общий прогресс: уроки (60%) + задачи (40%). */
    val percent: Int = run {
        val l = if (course.lessons.isEmpty()) 0.0 else lessonsCompleted.toDouble() / course.lessons.size
        val t = if (course.totalTasks == 0) 0.0 else tasksSolved.toDouble() / course.totalTasks
        ((l * 0.6 + t * 0.4) * 100).toInt().coerceIn(0, 100)
    }

    /** Текущий урок — первый не пройденный по порядку. */
    val currentLesson: Lesson = course.lessons.firstOrNull { lessons[it.id]?.completed != true } ?: course.lessons.last()
    val courseLevel: Int = currentLesson.levelId
    val allDone: Boolean = lessonsCompleted == course.lessons.size

    fun levelProgress(levelId: Int): Pair<Int, Int> {
        val ls = course.level(levelId)?.lessons ?: return 0 to 0
        return ls.count { lessons[it.id]?.completed == true } to ls.size
    }
}

class ProgressRepository(
    private val db: AppDatabase,
    private val content: ContentRepository,
    val clock: TrustedClock,
) {
    private val _rewards = MutableSharedFlow<Reward>(extraBufferCapacity = 8)
    val rewards: SharedFlow<Reward> = _rewards

    /** Вызывается после любого изменения прогресса (обновление виджетов). */
    var onChanged: (suspend () -> Unit)? = null

    suspend fun course() = content.course()

    fun summary(course: Course, today: Long): Flow<Summary> = combine(
        db.lessons().observeAll(), db.tasks().observeAll(), db.notes().observeAll(),
        db.days().observeAll(),
        combine(db.events().observeTotalXp(), db.meta().observe(KEY_FREEZES)) { xp, f -> xp to (f?.toIntOrNull() ?: INITIAL_FREEZES) },
    ) { l, t, n, d, xf ->
        Summary(course, l.associateBy { it.lessonId }, t.associateBy { it.taskId }, n.associateBy { it.lessonId }, d, xf.first, today, xf.second)
    }

    suspend fun snapshot(): Summary {
        val course = content.course()
        val today = clock.today()
        return Summary(
            course,
            db.lessons().all().associateBy { it.lessonId },
            db.tasks().all().associateBy { it.taskId },
            db.notes().all().associateBy { it.lessonId },
            db.days().all(),
            db.events().totalXp(),
            today,
            freezes(),
        )
    }

    fun observeLesson(id: String) = db.lessons().observe(id)
    fun observeTask(id: String) = db.tasks().observe(id)
    fun observeQuizHistory(lessonId: String) = db.quizzes().observeForLesson(lessonId)
    fun observeAllQuizzes() = db.quizzes().observeAll()
    fun observeAchievements() = db.achievements().observeAll()
    fun observeNotes() = db.notes().observeAll().map { list -> list.associateBy { it.lessonId } }
    suspend fun quizResult(id: Long) = db.quizzes().get(id)
    suspend fun taskProgress(id: String) = db.tasks().get(id)

    suspend fun freezes(): Int = db.meta().get(KEY_FREEZES)?.toIntOrNull() ?: INITIAL_FREEZES

    // ------------------------------------------------------------------ уроки

    suspend fun openLesson(lesson: Lesson) {
        val now = clock.nowMs()
        val cur = db.lessons().get(lesson.id) ?: LessonProgressEntity(lesson.id, lesson.levelId)
        db.lessons().upsert(cur.copy(lastOpenedAt = now))
    }

    suspend fun markTheoryRead(lesson: Lesson) {
        val cur = db.lessons().get(lesson.id) ?: LessonProgressEntity(lesson.id, lesson.levelId)
        if (!cur.theoryRead) db.lessons().upsert(cur.copy(theoryRead = true))
    }

    // ------------------------------------------------------------------ задачи

    suspend fun saveDraft(taskId: String, lessonId: String, code: String) {
        val cur = db.tasks().get(taskId) ?: TaskProgressEntity(taskId, lessonId)
        db.tasks().upsert(cur.copy(lastCode = code))
    }

    /** Записывает попытку проверки. Решённая задача засчитывается один раз. */
    suspend fun recordAttempt(taskId: String, code: String, passed: Boolean, dailyTaskId: String?): Reward {
        val course = content.course()
        val lesson = course.lessonOfTask(taskId) ?: return Reward()
        val task = course.task(taskId) ?: return Reward()
        val now = clock.nowMs()
        val cur = db.tasks().get(taskId) ?: TaskProgressEntity(taskId, lesson.id)
        val wasSolved = cur.solved
        db.tasks().upsert(
            cur.copy(
                attempts = cur.attempts + 1, lastCode = code,
                solved = cur.solved || passed, solvedAt = cur.solvedAt ?: if (passed) now else null,
            ),
        )
        if (!passed) return Reward()
        var reward = Reward()
        // Задача из списка повторения решена заново — следующий повтор позже.
        db.reviews().get(Spaced.taskKey(taskId))?.let { item ->
            val today = clock.today()
            if (Spaced.isDue(item, today)) reward += reviewAnswered(item, true, today)
        }
        if (!wasSolved) {
            reward += event("task:$taskId", "task", Xp.task(task.difficulty), true) { it.copy(tasks = it.tasks + 1) } ?: Reward()
        }
        if (dailyTaskId == taskId) {
            val day = clock.today()
            val r = event("daily_task:$day", "daily_task", Xp.DAILY_TASK, true) { it.copy(dailyTasks = it.dailyTasks + 1) }
            if (r != null) {
                db.daily().get(day)?.let { db.daily().upsert(it.copy(taskSolved = true)) }
                reward += r.copy(dailyTaskDone = true)
            }
        }
        return finish(reward)
    }

    suspend fun recordHint(taskId: String, lessonId: String, shown: Int) {
        val cur = db.tasks().get(taskId) ?: TaskProgressEntity(taskId, lessonId)
        if (shown > cur.hintsShown) db.tasks().upsert(cur.copy(hintsShown = shown))
    }

    suspend fun recordSolutionShown(taskId: String, lessonId: String) {
        val cur = db.tasks().get(taskId) ?: TaskProgressEntity(taskId, lessonId)
        db.tasks().upsert(cur.copy(solutionShown = true))
        // Задачу, которую пришлось подсмотреть, стоит решить заново самостоятельно.
        addReview(Spaced.taskKey(taskId), "task", lessonId, taskId)
    }

    // ------------------------------------------------------------------ повторение

    fun observeDueReviews(today: Long) = db.reviews().observeDue(today)
    fun observeActiveReviewCount() = db.reviews().observeActiveCount()

    private suspend fun addReview(key: String, kind: String, lessonId: String, ref: String) {
        val now = clock.nowMs()
        db.reviews().upsert(Spaced.added(db.reviews().get(key), key, kind, lessonId, ref, clock.today(), now))
    }

    /** Ответ на вопрос в разделе «Повторение». */
    suspend fun answerReview(key: String, correct: Boolean): Reward {
        val item = db.reviews().get(key) ?: return Reward()
        val r = reviewAnswered(item, correct, clock.today())
        return finish(r)
    }

    private suspend fun reviewAnswered(item: ReviewItemEntity, correct: Boolean, today: Long): Reward {
        db.reviews().upsert(Spaced.answered(item, correct, today))
        if (!correct) return Reward()
        return event("review:${item.key}:${item.stage}", "review", Xp.REVIEW, false) { it } ?: Reward()
    }

    // ------------------------------------------------------------------ тесты

    /** Сохраняет результат теста. Тест от 60% завершает урок. */
    suspend fun submitQuiz(lesson: Lesson, correct: Int, total: Int, answersJson: String, wrong: Set<Int> = emptySet()): Pair<Long, Reward> {
        val now = clock.nowMs()
        val today = clock.today()
        var reviewReward = Reward()
        for (i in lesson.quiz.indices) {
            val key = Spaced.quizKey(lesson.id, i)
            if (i in wrong) {
                addReview(key, "quiz", lesson.id, i.toString())
            } else {
                db.reviews().get(key)?.takeIf { Spaced.isDue(it, today) }?.let { reviewReward += reviewAnswered(it, true, today) }
            }
        }
        val id = db.quizzes().insert(QuizResultEntity(lessonId = lesson.id, correct = correct, total = total, takenAt = now, answersJson = answersJson))
        val percent = if (total == 0) 0 else correct * 100 / total
        val cur = db.lessons().get(lesson.id) ?: LessonProgressEntity(lesson.id, lesson.levelId)
        val passed = percent >= Xp.PASS_PERCENT
        db.lessons().upsert(
            cur.copy(
                bestQuizPercent = maxOf(cur.bestQuizPercent, percent),
                completed = cur.completed || passed,
                completedAt = cur.completedAt ?: if (passed) now else null,
                theoryRead = true,
            ),
        )
        var reward = reviewReward
        if (passed) {
            reward += event("quiz:${lesson.id}", "quiz", Xp.QUIZ_PASSED, true) { it.copy(quizzes = it.quizzes + 1) } ?: Reward()
            val l = event("lesson:${lesson.id}", "lesson", Xp.LESSON, true) { it.copy(lessons = it.lessons + 1) }
            if (l != null) reward += l.copy(lessonCompleted = true)
            if (percent == 100) reward += event("quiz_perfect:${lesson.id}", "quiz_perfect", Xp.QUIZ_PERFECT, false) { it } ?: Reward()
        }
        return id to finish(reward)
    }

    // ------------------------------------------------------------------ конспекты

    suspend fun startNote(lesson: Lesson) {
        val cur = db.notes().get(lesson.id) ?: NoteProgressEntity(lesson.id, lesson.levelId)
        if (cur.status == 0) db.notes().upsert(cur.copy(status = 1, startedAt = clock.nowMs()))
        onChanged?.invoke()
    }

    suspend fun markNoteRewritten(lesson: Lesson): Reward {
        val cur = db.notes().get(lesson.id) ?: NoteProgressEntity(lesson.id, lesson.levelId)
        val now = clock.nowMs()
        db.notes().upsert(cur.copy(status = 2, startedAt = cur.startedAt ?: now, rewrittenAt = now))
        return finish(event("note:${lesson.id}", "note", Xp.NOTE_REWRITTEN, false) { it.copy(notes = it.notes + 1) } ?: Reward())
    }

    /** «Открыть заново» — вернуть конспект в список для переписывания (XP повторно не начисляется). */
    suspend fun reopenNote(lesson: Lesson) {
        val cur = db.notes().get(lesson.id) ?: return
        db.notes().upsert(cur.copy(status = 1, startedAt = clock.nowMs()))
        onChanged?.invoke()
    }

    // ------------------------------------------------------------------ время и прочее

    suspend fun addStudyTime(seconds: Long) {
        if (seconds <= 0) return
        val day = clock.today()
        val capped = seconds.coerceAtMost(4 * 3600)
        db.withTransaction {
            val cur = db.days().get(day) ?: DayStatsEntity(day)
            db.days().upsert(cur.copy(studySeconds = cur.studySeconds + capped))
        }
    }

    suspend fun recordDailyQuestion(day: Long, correct: Boolean): Reward =
        if (correct) finish(event("daily_question:$day", "daily_question", Xp.DAILY_QUESTION, false) { it } ?: Reward()) else Reward()

    suspend fun onProgramSaved() = finish(Reward())

    /**
     * Ежедневное обслуживание серии: применяет заморозки к пропущенным дням
     * и начисляет новые заморозки за каждые 7 дней серии.
     */
    suspend fun maintainStreak() {
        val today = clock.today()
        db.withTransaction {
            val days = db.days().all()
            val active = days.filter { it.active }.map { it.day }.toSet()
            val frozen = days.filter { it.frozen }.map { it.day }.toSet()
            val toFreeze = StreakCalculator.daysToFreeze(active, frozen, today, freezes())
            if (toFreeze.isNotEmpty()) {
                for (d in toFreeze) db.days().upsert((db.days().get(d) ?: DayStatsEntity(d)).copy(frozen = true))
                db.meta().put(MetaEntity(KEY_FREEZES, (freezes() - toFreeze.size).toString()))
            }
        }
    }

    // ------------------------------------------------------------------ служебное

    private suspend fun event(key: String, type: String, xp: Int, streak: Boolean, stats: (DayStatsEntity) -> DayStatsEntity): Reward? {
        val now = clock.nowMs()
        val day = clock.dayOf(now)
        var inserted = false
        db.withTransaction {
            val id = db.events().insert(ActivityEventEntity(eventKey = key, type = type, day = day, timestamp = now, xp = xp, countsForStreak = streak))
            if (id != -1L) {
                inserted = true
                val cur = db.days().get(day) ?: DayStatsEntity(day)
                db.days().upsert(stats(cur).copy(xp = cur.xp + xp))
            }
        }
        return if (inserted) Reward(xp = xp) else null
    }

    private suspend fun finish(base: Reward): Reward {
        var reward = base
        val s = snapshot()
        // Бонусы за вехи серии и заморозки — каждая веха один раз.
        val streak = s.streak
        for (m in StreakCalculator.MILESTONES) {
            if (streak.current >= m && s.todayStats.active) {
                val bonus = Xp.streakMilestone(m)
                val r = event("streak_milestone:$m", "streak", bonus, false) { it }
                if (r != null) reward += r.copy(streakMilestone = m)
            }
        }
        if (streak.current > 0 && streak.current % 7 == 0 && streak.chainStart != null) {
            val key = "freeze_earned:${streak.chainStart}:${streak.current}"
            if (!db.events().exists(key)) {
                event(key, "freeze", 0, false) { it }
                db.meta().put(MetaEntity(KEY_FREEZES, (freezes() + 1).coerceAtMost(MAX_FREEZES).toString()))
            }
        }
        reward += checkAchievements()
        if (!reward.isEmpty || reward.dailyTaskDone) _rewards.tryEmit(reward)
        onChanged?.invoke()
        return reward
    }

    suspend fun checkAchievements(): Reward {
        val s = snapshot()
        val course = s.course
        val stats = AchievementStats(
            lessonsCompleted = s.lessonsCompleted,
            tasksSolved = s.tasksSolved,
            longestStreak = s.streak.longest,
            perfectQuizzes = s.lessons.values.count { it.bestQuizPercent == 100 },
            notesRewritten = s.notesRewritten,
            savedPrograms = db.programs().count(),
            projectLessonsCompleted = course.lessons.count { it.isProject && s.lessons[it.id]?.completed == true },
            totalXp = s.totalXp,
        )
        val now = clock.nowMs()
        val unlocked = Achievements.earned(stats).mapNotNull { id ->
            if (db.achievements().insert(AchievementEntity(id, now)) != -1L) Achievements.byId(id) else null
        }
        return Reward(newAchievements = unlocked)
    }

    companion object {
        const val KEY_FREEZES = "streak_freezes"
        const val INITIAL_FREEZES = 1
        const val MAX_FREEZES = 2
    }
}
