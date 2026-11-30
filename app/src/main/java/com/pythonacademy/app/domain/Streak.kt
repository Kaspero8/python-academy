package com.pythonacademy.app.domain

enum class StreakStatus {
    /** Ещё ни одного активного дня. */
    NONE,
    /** Сегодня уже засчитано. */
    DONE_TODAY,
    /** Серия жива, но сегодня ещё нужно позаниматься. */
    AT_RISK,
    /** Серия прервана. */
    BROKEN,
}

data class StreakInfo(
    val current: Int,
    val longest: Int,
    val totalActiveDays: Int,
    val missedDays: Int,
    val todayDone: Boolean,
    val status: StreakStatus,
    /** Первый день текущей серии (для начисления заморозок без повторов). */
    val chainStart: Long?,
)

object StreakCalculator {
    val MILESTONES = listOf(1, 3, 7, 14, 30, 60, 100, 365)

    /**
     * @param activeDays дни с полезной активностью (урок, задача, тест, задание дня)
     * @param frozenDays дни, сохранённые заморозкой: не увеличивают серию, но и не прерывают её
     */
    fun compute(activeDays: Set<Long>, frozenDays: Set<Long>, today: Long): StreakInfo {
        val active = activeDays.filter { it <= today }.toSet()
        val covered = active + frozenDays.filter { it <= today }
        val todayDone = today in active

        // Текущая серия: цепочка подряд идущих дней, заканчивающаяся сегодня или вчера.
        val end = when {
            today in covered -> today
            (today - 1) in covered -> today - 1
            else -> null
        }
        var current = 0
        var chainStart: Long? = null
        if (end != null) {
            var d = end
            while (d in covered) {
                if (d in active) current++
                chainStart = d
                d--
            }
        }

        // Самая длинная серия за всю историю.
        var longest = 0
        var run = 0
        var prev: Long? = null
        for (d in covered.sorted()) {
            run = if (prev != null && d == prev + 1) run else 0
            if (d in active) run++
            longest = maxOf(longest, run)
            prev = d
        }

        val first = active.minOrNull()
        val missed = if (first == null) 0 else ((first until today).count { it !in covered })

        val status = when {
            active.isEmpty() -> StreakStatus.NONE
            todayDone -> StreakStatus.DONE_TODAY
            current > 0 -> StreakStatus.AT_RISK
            else -> StreakStatus.BROKEN
        }
        return StreakInfo(current, maxOf(longest, current), active.size, missed, todayDone, status, chainStart)
    }

    /**
     * Какие пропущенные дни можно закрыть заморозкой. Заморозки тратятся, только если
     * их хватает на весь пропуск; иначе серия честно прерывается.
     */
    fun daysToFreeze(activeDays: Set<Long>, frozenDays: Set<Long>, today: Long, freezesAvailable: Int): List<Long> {
        val covered = (activeDays + frozenDays).filter { it < today }
        val lastCovered = covered.maxOrNull() ?: return emptyList()
        if (lastCovered >= today - 1) return emptyList()
        if (lastCovered !in activeDays && lastCovered !in frozenDays) return emptyList()
        val gap = ((lastCovered + 1) until today).toList()
        return if (gap.size <= freezesAvailable) gap else emptyList()
    }

    fun nextMilestone(current: Int): Int? = MILESTONES.firstOrNull { it > current }

    fun daysWord(n: Int): String {
        val m10 = n % 10
        val m100 = n % 100
        return when {
            m10 == 1 && m100 != 11 -> "день"
            m10 in 2..4 && m100 !in 12..14 -> "дня"
            else -> "дней"
        }
    }
}
