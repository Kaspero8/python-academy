package com.pythonacademy.app.domain

object Xp {
    const val LESSON = 50
    const val QUIZ_PASSED = 30
    const val QUIZ_PERFECT = 20
    const val NOTE_REWRITTEN = 15
    const val DAILY_QUESTION = 5
    /** Верный ответ при интервальном повторении (за каждый этап один раз). */
    const val REVIEW = 5
    const val DAILY_TASK = 25
    const val PASS_PERCENT = 60

    fun task(difficulty: String) = when (difficulty) {
        "easy" -> 10
        "medium" -> 20
        "hard" -> 30
        else -> 10
    }

    fun streakMilestone(days: Int) = when {
        days >= 365 -> 500
        days >= 100 -> 200
        days >= 30 -> 100
        days >= 7 -> 40
        days >= 3 -> 15
        else -> 0
    }
}

data class XpLevel(val level: Int, val title: String, val xpInLevel: Int, val xpForNext: Int, val total: Int) {
    val progress: Float get() = if (xpForNext <= 0) 1f else xpInLevel.toFloat() / xpForNext
}

object XpLevels {
    /** Порог уровня L: 50·L·(L−1) XP (1 → 0, 2 → 100, 3 → 300, 4 → 600 …). */
    fun threshold(level: Int): Int = 50 * level * (level - 1)

    private val titles = listOf(
        1 to "Новичок", 3 to "Ученик", 5 to "Стажёр", 8 to "Junior-разработчик",
        12 to "Разработчик", 16 to "Middle-разработчик", 20 to "Senior-питонист", 30 to "Мастер Python",
    )

    fun title(level: Int) = titles.last { level >= it.first }.second

    fun of(totalXp: Int): XpLevel {
        var level = 1
        while (threshold(level + 1) <= totalXp) level++
        val base = threshold(level)
        return XpLevel(level, title(level), totalXp - base, threshold(level + 1) - base, totalXp)
    }
}

data class AchievementDef(val id: String, val title: String, val description: String, val emoji: String)

data class AchievementStats(
    val lessonsCompleted: Int,
    val tasksSolved: Int,
    val longestStreak: Int,
    val perfectQuizzes: Int,
    val notesRewritten: Int,
    val savedPrograms: Int,
    val projectLessonsCompleted: Int,
    val totalXp: Int,
)

object Achievements {
    val all = listOf(
        AchievementDef("first_lesson", "Первый урок", "Пройдите первый урок", "🎓"),
        AchievementDef("first_task", "Первая задача", "Решите первую задачу", "✅"),
        AchievementDef("streak_3", "3 дня подряд", "Занимайтесь 3 дня подряд", "🔥"),
        AchievementDef("streak_7", "Неделя без пропусков", "Серия 7 дней", "🔥"),
        AchievementDef("streak_14", "Две недели", "Серия 14 дней", "🔥"),
        AchievementDef("streak_30", "Месяц практики", "Серия 30 дней", "🏅"),
        AchievementDef("streak_100", "Сто дней", "Серия 100 дней", "🏆"),
        AchievementDef("streak_365", "Целый год", "Серия 365 дней", "👑"),
        AchievementDef("tasks_100", "100 задач", "Решите 100 задач", "💯"),
        AchievementDef("lessons_50", "50 уроков", "Пройдите 50 уроков", "📚"),
        AchievementDef("first_project", "Первый проект", "Завершите первый проект из уровня «Реальные проекты»", "🚀"),
        AchievementDef("quiz_perfect", "Без единой ошибки", "Пройдите тест на 100%", "🎯"),
        AchievementDef("notes_10", "Аккуратный конспект", "Перепишите 10 конспектов в тетрадь", "📝"),
        AchievementDef("first_program", "Своя программа", "Сохраните свою программу в редакторе", "💾"),
        AchievementDef("xp_1000", "Тысяча XP", "Наберите 1000 XP", "⭐"),
    )

    fun byId(id: String) = all.firstOrNull { it.id == id }

    fun earned(s: AchievementStats): Set<String> = buildSet {
        if (s.lessonsCompleted >= 1) add("first_lesson")
        if (s.tasksSolved >= 1) add("first_task")
        for (n in listOf(3, 7, 14, 30, 100, 365)) if (s.longestStreak >= n) add("streak_$n")
        if (s.tasksSolved >= 100) add("tasks_100")
        if (s.lessonsCompleted >= 50) add("lessons_50")
        if (s.projectLessonsCompleted >= 1) add("first_project")
        if (s.perfectQuizzes >= 1) add("quiz_perfect")
        if (s.notesRewritten >= 10) add("notes_10")
        if (s.savedPrograms >= 1) add("first_program")
        if (s.totalXp >= 1000) add("xp_1000")
    }
}

object Answers {
    /** Сравнение текстового ответа: без учёта лишних пробелов по краям строк и регистра True/False. */
    fun matches(given: String, expected: String): Boolean {
        fun norm(s: String) = s.replace("\r\n", "\n").trim().lines().joinToString("\n") { it.trim().replace(Regex("\\s+"), " ") }
        val a = norm(given)
        val b = norm(expected)
        if (a == b) return true
        fun unquote(s: String) = if (s.length >= 2 && (s.first() == '\'' || s.first() == '"') && s.last() == s.first()) s.substring(1, s.length - 1) else s
        return unquote(a) == unquote(b)
    }
}
