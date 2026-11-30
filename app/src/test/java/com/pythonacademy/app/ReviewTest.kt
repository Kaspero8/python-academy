package com.pythonacademy.app

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import com.pythonacademy.app.data.content.ContentRepository
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.data.db.ReviewItemEntity
import com.pythonacademy.app.domain.ClockSnapshot
import com.pythonacademy.app.domain.ClockStore
import com.pythonacademy.app.domain.ProgressRepository
import com.pythonacademy.app.domain.Spaced
import com.pythonacademy.app.domain.TrustedClock
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.time.ZoneOffset

class SpacedTest {
    private fun item(stage: Int = 0, due: Long = 10) = ReviewItemEntity("quiz:l:0", "quiz", "l", "0", stage, due, 0)

    @Test fun intervals1_3_7ThenDone() {
        var it = Spaced.added(null, "quiz:l:0", "quiz", "l", "0", today = 10, now = 0)
        assertEquals(11, it.dueDay)
        it = Spaced.answered(it, true, 11); assertEquals(1, it.stage); assertEquals(14, it.dueDay)
        it = Spaced.answered(it, true, 14); assertEquals(2, it.stage); assertEquals(21, it.dueDay)
        it = Spaced.answered(it, true, 21); assertTrue(it.done)
    }

    @Test fun wrongAnswerRestartsCycle() {
        val it = Spaced.answered(item(stage = 2, due = 30), false, 30)
        assertEquals(0, it.stage); assertEquals(31, it.dueDay); assertFalse(it.done)
    }

    @Test fun newMistakeOnLearnedItemReopensIt() {
        val learned = item(stage = 3).copy(done = true)
        val again = Spaced.added(learned, learned.key, "quiz", "l", "0", today = 50, now = 1)
        assertFalse(again.done); assertEquals(0, again.stage); assertEquals(51, again.dueDay)
    }
}

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], application = android.app.Application::class)
class ReviewRepositoryTest {
    private lateinit var db: AppDatabase
    private lateinit var repo: ProgressRepository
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
        repo = ProgressRepository(db, content, TrustedClock(store, { wall }, { elapsed }, { "boot" }, { ZoneOffset.UTC }))
    }

    @After fun tearDown() = db.close()

    private fun nextDay(n: Int = 1) { wall += n * dayMs; elapsed += n * dayMs }

    @Test fun wrongQuizAnswersComeBackTomorrow() = runTest {
        val lesson = content.course().lessons.first()
        repo.submitQuiz(lesson, lesson.quiz.size - 1, lesson.quiz.size, "[]", wrong = setOf(1))
        val today = repo.clock.today()
        assertTrue(repo.observeDueReviews(today).first().isEmpty())
        val tomorrow = repo.observeDueReviews(today + 1).first()
        assertEquals(listOf(Spaced.quizKey(lesson.id, 1)), tomorrow.map { it.key })

        nextDay()
        val reward = repo.answerReview(Spaced.quizKey(lesson.id, 1), correct = true)
        assertTrue(reward.xp > 0)
        val item = db.reviews().get(Spaced.quizKey(lesson.id, 1))!!
        assertEquals(1, item.stage); assertEquals(today + 1 + 3, item.dueDay)
        // Повторный ответ в тот же этап XP не даёт.
        db.reviews().upsert(item.copy(stage = 0))
        assertEquals(0, repo.answerReview(item.key, correct = true).xp)
    }

    @Test fun shownSolutionBecomesTaskReviewAndSolvingAdvancesIt() = runTest {
        val lesson = content.course().lessons.first()
        val task = lesson.tasks.first()
        repo.recordSolutionShown(task.id, lesson.id)
        assertNull(repo.observeDueReviews(repo.clock.today()).first().firstOrNull())
        nextDay()
        assertEquals(1, repo.observeDueReviews(repo.clock.today()).first().size)
        repo.recordAttempt(task.id, task.solution, passed = true, dailyTaskId = null)
        assertTrue(repo.observeDueReviews(repo.clock.today()).first().isEmpty())
        assertEquals(1, db.reviews().get(Spaced.taskKey(task.id))!!.stage)
    }
}
