package com.pythonacademy.app

import androidx.room.testing.MigrationTestHelper
import androidx.sqlite.db.framework.FrameworkSQLiteOpenHelperFactory
import androidx.test.platform.app.InstrumentationRegistry
import com.pythonacademy.app.data.db.AppDatabase
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/**
 * Обновление приложения не должно терять прогресс: база версии 1 (приложение 1.0.0)
 * переводится в версию 2 миграцией, и Room сверяет итоговую схему с app/schemas/2.json.
 */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], application = android.app.Application::class)
class MigrationTest {
    private val dbName = "migration-test.db"

    @get:Rule
    val helper = MigrationTestHelper(
        InstrumentationRegistry.getInstrumentation(),
        AppDatabase::class.java,
        emptyList(),
        FrameworkSQLiteOpenHelperFactory(),
    )

    @Test fun migrate1To2KeepsProgress() {
        helper.createDatabase(dbName, 1).use { db ->
            db.execSQL("INSERT INTO lesson_progress (lessonId, levelId, theoryRead, completed, completedAt, bestQuizPercent, lastOpenedAt) VALUES ('l1_01', 1, 1, 1, 1000, 80, 1000)")
            db.execSQL("INSERT INTO task_progress (taskId, lessonId, attempts, solved, solvedAt, lastCode, hintsShown, solutionShown) VALUES ('l1_01_t1', 'l1_01', 2, 1, 1000, 'print(1)', 1, 0)")
            db.execSQL("INSERT INTO activity_events (eventKey, type, day, timestamp, xp, countsForStreak) VALUES ('task:l1_01_t1', 'task', 20000, 1000, 10, 1)")
        }
        val db = helper.runMigrationsAndValidate(dbName, 2, true, AppDatabase.MIGRATION_1_2)
        db.query("SELECT bestQuizPercent FROM lesson_progress WHERE lessonId = 'l1_01'").use {
            assertTrue(it.moveToFirst()); assertEquals(80, it.getInt(0))
        }
        db.query("SELECT lastCode FROM task_progress").use {
            assertTrue(it.moveToFirst()); assertEquals("print(1)", it.getString(0))
        }
        db.query("SELECT SUM(xp) FROM activity_events").use {
            assertTrue(it.moveToFirst()); assertEquals(10, it.getInt(0))
        }
        db.execSQL("INSERT INTO review_items (`key`, kind, lessonId, ref, stage, dueDay, createdAt, lastReviewedDay, done) VALUES ('task:x', 'task', 'l1_01', 'x', 0, 20001, 1, NULL, 0)")
        db.query("SELECT COUNT(*) FROM review_items").use { assertTrue(it.moveToFirst()); assertEquals(1, it.getInt(0)) }
    }

    /** Защита от забытой миграции: каждая версия схемы должна иметь путь от версии 1. */
    @Test fun everyVersionHasMigrationPath() {
        val versions = AppDatabase.MIGRATIONS.map { it.startVersion to it.endVersion }
        var v = 1
        while (true) {
            val next = versions.firstOrNull { it.first == v } ?: break
            v = next.second
        }
        val current = AppDatabase.VERSION
        assertEquals("нет миграции до текущей версии базы", current, v)
    }
}
