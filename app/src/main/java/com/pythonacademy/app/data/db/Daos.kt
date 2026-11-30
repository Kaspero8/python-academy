package com.pythonacademy.app.data.db

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Upsert
import kotlinx.coroutines.flow.Flow

@Dao
interface LessonDao {
    @Query("SELECT * FROM lesson_progress") fun observeAll(): Flow<List<LessonProgressEntity>>
    @Query("SELECT * FROM lesson_progress") suspend fun all(): List<LessonProgressEntity>
    @Query("SELECT * FROM lesson_progress WHERE lessonId = :id") suspend fun get(id: String): LessonProgressEntity?
    @Query("SELECT * FROM lesson_progress WHERE lessonId = :id") fun observe(id: String): Flow<LessonProgressEntity?>
    @Upsert suspend fun upsert(e: LessonProgressEntity)
    @Query("SELECT COUNT(*) FROM lesson_progress WHERE completed = 1") suspend fun completedCount(): Int
    @Query("DELETE FROM lesson_progress") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<LessonProgressEntity>)
}

@Dao
interface TaskDao {
    @Query("SELECT * FROM task_progress") fun observeAll(): Flow<List<TaskProgressEntity>>
    @Query("SELECT * FROM task_progress") suspend fun all(): List<TaskProgressEntity>
    @Query("SELECT * FROM task_progress WHERE taskId = :id") suspend fun get(id: String): TaskProgressEntity?
    @Query("SELECT * FROM task_progress WHERE taskId = :id") fun observe(id: String): Flow<TaskProgressEntity?>
    @Upsert suspend fun upsert(e: TaskProgressEntity)
    @Query("SELECT COUNT(*) FROM task_progress WHERE solved = 1") suspend fun solvedCount(): Int
    @Query("DELETE FROM task_progress") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<TaskProgressEntity>)
}

@Dao
interface NoteDao {
    @Query("SELECT * FROM note_progress") fun observeAll(): Flow<List<NoteProgressEntity>>
    @Query("SELECT * FROM note_progress") suspend fun all(): List<NoteProgressEntity>
    @Query("SELECT * FROM note_progress WHERE lessonId = :id") suspend fun get(id: String): NoteProgressEntity?
    @Upsert suspend fun upsert(e: NoteProgressEntity)
    @Query("SELECT COUNT(*) FROM note_progress WHERE status = 2") suspend fun rewrittenCount(): Int
    @Query("DELETE FROM note_progress") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<NoteProgressEntity>)
}

@Dao
interface QuizDao {
    @Insert suspend fun insert(e: QuizResultEntity): Long
    @Query("SELECT * FROM quiz_results WHERE id = :id") suspend fun get(id: Long): QuizResultEntity?
    @Query("SELECT * FROM quiz_results WHERE lessonId = :lessonId ORDER BY takenAt DESC") fun observeForLesson(lessonId: String): Flow<List<QuizResultEntity>>
    @Query("SELECT * FROM quiz_results ORDER BY takenAt DESC") fun observeAll(): Flow<List<QuizResultEntity>>
    @Query("SELECT * FROM quiz_results") suspend fun all(): List<QuizResultEntity>
    @Query("SELECT COUNT(DISTINCT lessonId) FROM quiz_results WHERE correct * 100 >= total * 60") suspend fun passedCount(): Int
    @Query("DELETE FROM quiz_results") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<QuizResultEntity>)
}

@Dao
interface EventDao {
    /** Возвращает -1, если событие с таким ключом уже было (повтор не засчитывается). */
    @Insert(onConflict = OnConflictStrategy.IGNORE) suspend fun insert(e: ActivityEventEntity): Long
    @Query("SELECT EXISTS(SELECT 1 FROM activity_events WHERE eventKey = :key)") suspend fun exists(key: String): Boolean
    @Query("SELECT COALESCE(SUM(xp), 0) FROM activity_events") fun observeTotalXp(): Flow<Int>
    @Query("SELECT COALESCE(SUM(xp), 0) FROM activity_events") suspend fun totalXp(): Int
    @Query("SELECT * FROM activity_events") suspend fun all(): List<ActivityEventEntity>
    @Query("SELECT COUNT(*) FROM activity_events") fun observeCount(): Flow<Int>
    @Query("DELETE FROM activity_events") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<ActivityEventEntity>)
}

@Dao
interface DayStatsDao {
    @Query("SELECT * FROM day_stats WHERE day = :day") suspend fun get(day: Long): DayStatsEntity?
    @Upsert suspend fun upsert(e: DayStatsEntity)
    @Query("SELECT * FROM day_stats ORDER BY day") fun observeAll(): Flow<List<DayStatsEntity>>
    @Query("SELECT * FROM day_stats ORDER BY day") suspend fun all(): List<DayStatsEntity>
    @Query("SELECT COALESCE(SUM(studySeconds), 0) FROM day_stats") suspend fun totalSeconds(): Long
    @Query("DELETE FROM day_stats") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<DayStatsEntity>)
}

@Dao
interface AchievementDao {
    @Insert(onConflict = OnConflictStrategy.IGNORE) suspend fun insert(e: AchievementEntity): Long
    @Query("SELECT * FROM achievements") fun observeAll(): Flow<List<AchievementEntity>>
    @Query("SELECT * FROM achievements") suspend fun all(): List<AchievementEntity>
    @Query("DELETE FROM achievements") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<AchievementEntity>)
}

@Dao
interface ProgramDao {
    @Query("SELECT * FROM saved_programs ORDER BY updatedAt DESC") fun observeAll(): Flow<List<SavedProgramEntity>>
    @Query("SELECT * FROM saved_programs") suspend fun all(): List<SavedProgramEntity>
    @Query("SELECT * FROM saved_programs WHERE id = :id") suspend fun get(id: Long): SavedProgramEntity?
    @Insert suspend fun insert(e: SavedProgramEntity): Long
    @Upsert suspend fun upsert(e: SavedProgramEntity)
    @Query("DELETE FROM saved_programs WHERE id = :id") suspend fun delete(id: Long)
    @Query("SELECT COUNT(*) FROM saved_programs") suspend fun count(): Int
    @Query("DELETE FROM saved_programs") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<SavedProgramEntity>)
}

@Dao
interface DailyDao {
    @Query("SELECT * FROM daily WHERE day = :day") suspend fun get(day: Long): DailyEntity?
    @Query("SELECT * FROM daily WHERE day = :day") fun observe(day: Long): Flow<DailyEntity?>
    @Insert(onConflict = OnConflictStrategy.IGNORE) suspend fun insertIfAbsent(e: DailyEntity): Long
    @Upsert suspend fun upsert(e: DailyEntity)
    @Query("SELECT * FROM daily") suspend fun all(): List<DailyEntity>
    @Query("DELETE FROM daily") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<DailyEntity>)
}

@Dao
interface MetaDao {
    @Query("SELECT value FROM meta WHERE `key` = :key") suspend fun get(key: String): String?
    @Upsert suspend fun put(e: MetaEntity)
    @Query("SELECT * FROM meta") suspend fun all(): List<MetaEntity>
    @Query("SELECT value FROM meta WHERE `key` = :key") fun observe(key: String): Flow<String?>
    @Query("DELETE FROM meta") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<MetaEntity>)
}

@Dao
interface ResourceDao {
    @Query("SELECT * FROM resources ORDER BY section, title") fun observeAll(): Flow<List<ResourceEntity>>
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<ResourceEntity>)
    @Query("DELETE FROM resources WHERE sourceName = :source") suspend fun deleteSource(source: String)
}

@Dao
interface ReviewDao {
    @Query("SELECT * FROM review_items WHERE done = 0 AND dueDay <= :day ORDER BY dueDay, createdAt") fun observeDue(day: Long): Flow<List<ReviewItemEntity>>
    @Query("SELECT * FROM review_items WHERE done = 0 AND dueDay <= :day ORDER BY dueDay, createdAt") suspend fun due(day: Long): List<ReviewItemEntity>
    @Query("SELECT COUNT(*) FROM review_items WHERE done = 0") fun observeActiveCount(): Flow<Int>
    @Query("SELECT * FROM review_items WHERE `key` = :key") suspend fun get(key: String): ReviewItemEntity?
    @Upsert suspend fun upsert(e: ReviewItemEntity)
    @Query("SELECT * FROM review_items") suspend fun all(): List<ReviewItemEntity>
    @Query("DELETE FROM review_items") suspend fun clear()
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertAll(items: List<ReviewItemEntity>)
}
