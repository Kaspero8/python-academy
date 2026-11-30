package com.pythonacademy.app.data.db

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

@Database(
    entities = [
        LessonProgressEntity::class, TaskProgressEntity::class, NoteProgressEntity::class,
        QuizResultEntity::class, ActivityEventEntity::class, DayStatsEntity::class,
        AchievementEntity::class, SavedProgramEntity::class, DailyEntity::class,
        MetaEntity::class, ResourceEntity::class, ReviewItemEntity::class,
    ],
    version = AppDatabase.VERSION,
    exportSchema = true,
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun lessons(): LessonDao
    abstract fun tasks(): TaskDao
    abstract fun notes(): NoteDao
    abstract fun quizzes(): QuizDao
    abstract fun events(): EventDao
    abstract fun days(): DayStatsDao
    abstract fun achievements(): AchievementDao
    abstract fun programs(): ProgramDao
    abstract fun daily(): DailyDao
    abstract fun meta(): MetaDao
    abstract fun resources(): ResourceDao
    abstract fun reviews(): ReviewDao

    companion object {
        /** Текущая версия схемы. При изменении — новая миграция в [MIGRATIONS]. */
        const val VERSION = 2

        @Volatile private var instance: AppDatabase? = null

        fun get(context: Context): AppDatabase = instance ?: synchronized(this) {
            instance ?: Room.databaseBuilder(context.applicationContext, AppDatabase::class.java, "python_academy.db")
                .addMigrations(*MIGRATIONS)
                .build().also { instance = it }
        }

        /**
         * Каждое изменение схемы — новая версия и миграция здесь. Разрушающая миграция
         * (fallbackToDestructiveMigration) намеренно не используется: прогресс терять нельзя.
         * Схемы версий лежат в app/schemas, их сверяет тест MigrationTest.
         */
        val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    "CREATE TABLE IF NOT EXISTS `review_items` (`key` TEXT NOT NULL, `kind` TEXT NOT NULL, " +
                        "`lessonId` TEXT NOT NULL, `ref` TEXT NOT NULL, `stage` INTEGER NOT NULL, `dueDay` INTEGER NOT NULL, " +
                        "`createdAt` INTEGER NOT NULL, `lastReviewedDay` INTEGER, `done` INTEGER NOT NULL, PRIMARY KEY(`key`))",
                )
                db.execSQL("CREATE INDEX IF NOT EXISTS `index_review_items_dueDay` ON `review_items` (`dueDay`)")
            }
        }

        val MIGRATIONS = arrayOf(MIGRATION_1_2)
    }
}
