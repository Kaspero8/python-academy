package com.pythonacademy.app

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import com.pythonacademy.app.data.content.ContentRepository
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.domain.ClockSnapshot
import com.pythonacademy.app.domain.ClockStore
import com.pythonacademy.app.domain.DailyRepository
import com.pythonacademy.app.domain.ProgressRepository
import com.pythonacademy.app.domain.TrustedClock
import com.pythonacademy.app.domain.Xp
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.time.ZoneOffset

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], application = android.app.Application::class)
class ProgressRepositoryTest {
    private lateinit var db: AppDatabase
    private lateinit var repo: ProgressRepository
    private lateinit var daily: DailyRepository
    private lateinit var content: ContentRepository
    private val dayMs = 86_400_000L
    private var wall = 20_000 * dayMs + 10 * 3_600_000L
    private var elapsed = 1_000L

    @Before fun setUp() {
        val ctx = ApplicationProvider.getApplicationContext<Context>()
        db = Room.inMemoryDatabaseBuilder(ctx, AppDatabase::class.java).allowMainThreadQueries().build()
        content = ContentRepository(ctx)
        val store = object : ClockStore {
            var s: ClockSnapshot? = null
            override suspend fun read() = s
            override suspend fun write(s: ClockSnapshot) { this.s = s }
        }
        val clock = TrustedClock(store, { wall }, { elapsed }, { "boot" }, { ZoneOffset.UTC })
        repo = ProgressRepository(db, content, clock)
        daily = DailyRepository(db, content, repo)
    }

    @After fun tearDown() = db.close()

    private fun nextDay(n: Int = 1) { wall += n * dayMs; elapsed += n * dayMs }

    @Test fun taskXpOnlyOnce() = runTest {
        val course = content.course()
        val task = course.lessons.first().tasks.first()
        val r1 = repo.recordAttempt(task.id, "x", true, null)
        val r2 = repo.recordAttempt(task.id, "x", true, null)
        assertEquals(Xp.task(task.difficulty), r1.xp)
        assertEquals(0, r2.xp)
        assertTrue(r1.newAchievements.any { it.id == "first_task" })
        val s = repo.snapshot()
        assertEquals(1, s.tasksSolved)
        assertEquals(1, s.streak.current)
        assertEquals(2, db.tasks().get(task.id)!!.attempts)
    }

    @Test fun failedAttemptDoesNotCountForStreak() = runTest {
        val task = content.course().lessons.first().tasks.first()
        repo.recordAttempt(task.id, "x", false, null)
        assertEquals(0, repo.snapshot().streak.current)
    }

    @Test fun quizCompletesLesson() = runTest {
        val lesson = content.course().lessons.first()
        val (_, low) = repo.submitQuiz(lesson, 1, 5, "[]")
        assertEquals(0, low.xp)
        val (_, ok) = repo.submitQuiz(lesson, 5, 5, "[]")
        assertTrue(ok.lessonCompleted)
        assertEquals(Xp.QUIZ_PASSED + Xp.LESSON + Xp.QUIZ_PERFECT, ok.xp - (ok.streakMilestone?.let { Xp.streakMilestone(it) } ?: 0))
        val again = repo.submitQuiz(lesson, 5, 5, "[]").second
        assertEquals(0, again.xp)
        assertEquals(1, repo.snapshot().lessonsCompleted)
    }

    @Test fun streakAcrossDaysAndFreeze() = runTest {
        val tasks = content.course().lessons.flatMap { it.tasks }
        repo.recordAttempt(tasks[0].id, "", true, null)
        nextDay(); repo.recordAttempt(tasks[1].id, "", true, null)
        assertEquals(2, repo.snapshot().streak.current)
        // Пропускаем один день: заморозка (1 стартовая) спасает серию
        nextDay(2)
        repo.maintainStreak()
        assertEquals(0, repo.freezes())
        repo.recordAttempt(tasks[2].id, "", true, null)
        assertEquals(3, repo.snapshot().streak.current)
        // Пропускаем ещё день без заморозок — серия обнуляется
        nextDay(2)
        repo.maintainStreak()
        val s = repo.snapshot().streak
        assertEquals(0, s.current)
        assertEquals(3, s.longest)
    }

    @Test fun clockTamperingDoesNotAddDays() = runTest {
        val tasks = content.course().lessons.flatMap { it.tasks }
        repo.recordAttempt(tasks[0].id, "", true, null)
        wall += 3 * dayMs // перевели часы вперёд, реального времени прошло 0
        repo.recordAttempt(tasks[1].id, "", true, null)
        val s = repo.snapshot()
        assertEquals(1, s.streak.current)
        assertEquals(1, s.streak.totalActiveDays)
    }

    @Test fun dailyIsStableAndAnsweredOnce() = runTest {
        val d1 = daily.today()
        val d2 = daily.today()
        assertEquals(d1.question.question, d2.question.question)
        assertEquals(d1.task.id, d2.task.id)
        assertTrue(d1.question.options.size in 2..3)
        assertTrue(d1.question.correctPosition >= 0)
        val a = daily.answer(d1.question.correctPosition)
        assertEquals(true, a.question.correct)
        val b = daily.answer(0)
        assertEquals(a.question.chosen, b.question.chosen)
        // Задание дня засчитывается и даёт бонус
        val r = repo.recordAttempt(d1.task.id, "", true, d1.task.id)
        assertTrue(r.dailyTaskDone)
        assertTrue(daily.today().taskSolved)
    }
}
