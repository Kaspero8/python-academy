package com.pythonacademy.app.data.db

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

@Database(
    entities = [
        LessonProgressEntity::class, TaskProgressEntity::class, NoteProgressEntity::class,
        QuizResultEntity::class, ActivityEventEntity::class, DayStatsEntity::class,
        AchievementEntity::class, SavedProgramEntity::class, DailyEntity::class,
        MetaEntity::class, ResourceEntity::class,
    ],
    version = 1,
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

    companion object {
        @Volatile private var instance: AppDatabase? = null

        fun get(context: Context): AppDatabase = instance ?: synchronized(this) {
            instance ?: Room.databaseBuilder(context.applicationContext, AppDatabase::class.java, "python_academy.db")
                .build().also { instance = it }
        }
    }
}
