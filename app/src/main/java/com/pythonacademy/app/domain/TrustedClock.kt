package com.pythonacademy.app.domain

import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import kotlin.math.abs
import kotlin.math.max

/** Хранилище для доверенного времени (в приложении — таблица meta в Room). */
interface ClockStore {
    suspend fun read(): ClockSnapshot?
    suspend fun write(s: ClockSnapshot)
}

data class ClockSnapshot(val trustedMs: Long, val elapsedMs: Long, val bootId: String)

/**
 * Защита серии от перевода системных часов.
 *
 * В пределах одной загрузки устройства время отсчитывается по монотонным часам
 * (elapsedRealtime), которые нельзя перевести вручную. Если системное время
 * расходится с ожидаемым больше чем на [toleranceMs], используется ожидаемое.
 * После перезагрузки время не может «уйти назад» относительно последнего
 * доверенного значения, поэтому перевод часов назад не даёт засчитать день повторно.
 */
class TrustedClock(
    private val store: ClockStore,
    private val wall: () -> Long = { System.currentTimeMillis() },
    private val elapsed: () -> Long,
    private val bootId: () -> String,
    private val zone: () -> ZoneId = { ZoneId.systemDefault() },
    private val toleranceMs: Long = 15 * 60 * 1000L,
) {
    private val mutex = Mutex()

    suspend fun nowMs(): Long = mutex.withLock {
        val w = wall()
        val e = elapsed()
        val b = bootId()
        val last = store.read()
        val trusted = when {
            last == null -> w
            last.bootId == b && e >= last.elapsedMs -> {
                val expected = last.trustedMs + (e - last.elapsedMs)
                if (abs(w - expected) > toleranceMs) expected else w
            }
            else -> max(w, last.trustedMs)
        }
        store.write(ClockSnapshot(trusted, e, b))
        trusted
    }

    /** Подозрительно ли системное время прямо сейчас (для подсказки пользователю). */
    suspend fun isSystemClockAdjusted(): Boolean = abs(wall() - nowMs()) > toleranceMs

    suspend fun today(): Long = dayOf(nowMs())

    fun dayOf(ms: Long): Long = Instant.ofEpochMilli(ms).atZone(zone()).toLocalDate().toEpochDay()

    fun date(day: Long): LocalDate = LocalDate.ofEpochDay(day)
}
