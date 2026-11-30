package com.pythonacademy.app

import com.pythonacademy.app.domain.ClockSnapshot
import com.pythonacademy.app.domain.ClockStore
import com.pythonacademy.app.domain.TrustedClock
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Test
import java.time.ZoneOffset

class TrustedClockTest {
    private class MemStore : ClockStore {
        var s: ClockSnapshot? = null
        override suspend fun read() = s
        override suspend fun write(s: ClockSnapshot) { this.s = s }
    }

    private val day = 86_400_000L

    @Test fun normalTimeFlows() = runTest {
        var wall = 100 * day; var elapsed = 1000L
        val c = TrustedClock(MemStore(), { wall }, { elapsed }, { "boot1" }, { ZoneOffset.UTC })
        assertEquals(100L, c.today())
        wall += day; elapsed += day
        assertEquals(101L, c.today())
    }

    @Test fun manualForwardJumpIgnoredWithinBoot() = runTest {
        var wall = 100 * day; var elapsed = 1000L
        val c = TrustedClock(MemStore(), { wall }, { elapsed }, { "boot1" }, { ZoneOffset.UTC })
        c.nowMs()
        wall += 5 * day; elapsed += 60_000 // часы переведены на 5 дней вперёд, прошла минута
        assertEquals(100L, c.today())
    }

    @Test fun backwardJumpIgnoredWithinBoot() = runTest {
        var wall = 100 * day + 3_600_000; var elapsed = 1000L
        val c = TrustedClock(MemStore(), { wall }, { elapsed }, { "boot1" }, { ZoneOffset.UTC })
        c.nowMs()
        wall -= 3 * day; elapsed += 60_000
        assertEquals(100L, c.today())
    }

    @Test fun afterRebootClockCannotGoBack() = runTest {
        var wall = 100 * day; var elapsed = 1000L; var boot = "b1"
        val c = TrustedClock(MemStore(), { wall }, { elapsed }, { boot }, { ZoneOffset.UTC })
        c.nowMs()
        boot = "b2"; elapsed = 10; wall -= 2 * day
        assertEquals(100L, c.today())
    }

    @Test fun smallNtpCorrectionAccepted() = runTest {
        var wall = 100 * day; var elapsed = 1000L
        val c = TrustedClock(MemStore(), { wall }, { elapsed }, { "b" }, { ZoneOffset.UTC })
        c.nowMs()
        wall += 60_000 + 30_000; elapsed += 60_000
        assertEquals(wall, c.nowMs())
    }
}
