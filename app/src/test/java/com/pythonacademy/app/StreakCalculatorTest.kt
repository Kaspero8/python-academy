package com.pythonacademy.app

import com.pythonacademy.app.domain.StreakCalculator
import com.pythonacademy.app.domain.StreakStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class StreakCalculatorTest {
    private val today = 20_000L

    @Test fun empty() {
        val s = StreakCalculator.compute(emptySet(), emptySet(), today)
        assertEquals(0, s.current); assertEquals(StreakStatus.NONE, s.status)
    }

    @Test fun activeTodayCountsOnce() {
        val s = StreakCalculator.compute(setOf(today), emptySet(), today)
        assertEquals(1, s.current); assertTrue(s.todayDone); assertEquals(StreakStatus.DONE_TODAY, s.status)
    }

    @Test fun consecutiveDays() {
        val s = StreakCalculator.compute(setOf(today - 2, today - 1, today), emptySet(), today)
        assertEquals(3, s.current); assertEquals(3, s.longest)
    }

    @Test fun yesterdayKeepsStreakAlive() {
        val s = StreakCalculator.compute(setOf(today - 2, today - 1), emptySet(), today)
        assertEquals(2, s.current); assertFalse(s.todayDone); assertEquals(StreakStatus.AT_RISK, s.status)
    }

    @Test fun missedFullDayResets() {
        val s = StreakCalculator.compute(setOf(today - 5, today - 4, today - 3, today - 2), emptySet(), today)
        assertEquals(0, s.current); assertEquals(4, s.longest); assertEquals(StreakStatus.BROKEN, s.status)
        assertEquals(1, s.missedDays)
    }

    @Test fun frozenDayBridgesButDoesNotAdd() {
        val s = StreakCalculator.compute(setOf(today - 3, today - 2, today), setOf(today - 1), today)
        assertEquals(3, s.current); assertEquals(0, s.missedDays)
    }

    @Test fun futureDaysIgnored() {
        val s = StreakCalculator.compute(setOf(today, today + 1, today + 2), emptySet(), today)
        assertEquals(1, s.current)
    }

    @Test fun freezeOnlyIfEnough() {
        val active = setOf(today - 4, today - 3)
        assertEquals(listOf(today - 2, today - 1), StreakCalculator.daysToFreeze(active, emptySet(), today, 2))
        assertTrue(StreakCalculator.daysToFreeze(active, emptySet(), today, 1).isEmpty())
        assertTrue(StreakCalculator.daysToFreeze(setOf(today - 1), emptySet(), today, 2).isEmpty())
    }

    @Test fun russianDaysWord() {
        assertEquals("день", StreakCalculator.daysWord(1))
        assertEquals("дня", StreakCalculator.daysWord(3))
        assertEquals("дней", StreakCalculator.daysWord(5))
        assertEquals("дней", StreakCalculator.daysWord(11))
        assertEquals("день", StreakCalculator.daysWord(21))
        assertEquals("дней", StreakCalculator.daysWord(14))
    }
}
