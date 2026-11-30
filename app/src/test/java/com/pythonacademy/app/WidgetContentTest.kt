package com.pythonacademy.app

import androidx.compose.ui.unit.DpSize
import androidx.compose.ui.unit.dp
import androidx.glance.appwidget.testing.unit.runGlanceAppWidgetUnitTest
import androidx.glance.testing.unit.hasText
import androidx.test.core.app.ApplicationProvider
import com.pythonacademy.app.domain.StreakInfo
import com.pythonacademy.app.domain.StreakStatus
import com.pythonacademy.app.widget.MainContent
import com.pythonacademy.app.widget.StreakContent
import com.pythonacademy.app.widget.StreakWidget
import com.pythonacademy.app.widget.MainWidget
import com.pythonacademy.app.widget.WidgetData
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** Содержимое виджетов во всех размерах и состояниях серии (Glance unit-тесты). */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], application = android.app.Application::class)
class WidgetContentTest {
    private val ctx get() = ApplicationProvider.getApplicationContext<android.content.Context>()

    private fun data(current: Int, longest: Int, status: StreakStatus, today: Long = 20_000) = WidgetData(
        levelTitle = "Основы программирования", courseLevel = 1, currentLesson = "Переменные", percent = 12,
        tasksSolved = 40, totalTasks = 424,
        streak = StreakInfo(current, longest, 30, 2, status == StreakStatus.DONE_TODAY, status, null),
        xpLevel = 3, question = null, dailyTaskTitle = "Сумма", dailyTaskSolved = false,
        activeDays = (today - current + 1..today).toSet(), frozenDays = emptySet(), today = today,
    )

    @Test fun smallStreakShowsNumberAndLabel() = runGlanceAppWidgetUnitTest {
        setAppWidgetSize(StreakWidget.SMALL)
        setContext(ctx)
        provideComposable { StreakContent(ctx, data(12, 21, StreakStatus.DONE_TODAY)) }
        onNode(hasText("12")).assertExists()
        onNode(hasText("дней подряд")).assertExists()
    }

    @Test fun mediumStreakShowsRecordAndTodayDone() = runGlanceAppWidgetUnitTest {
        setAppWidgetSize(StreakWidget.MEDIUM)
        setContext(ctx)
        provideComposable { StreakContent(ctx, data(12, 21, StreakStatus.DONE_TODAY)) }
        onNode(hasText("ДНЕЙ ПОДРЯД")).assertExists()
        onNode(hasText("Рекорд: 21 день")).assertExists()
        onNode(hasText("выполнено ✓")).assertExists()
    }

    @Test fun mediumStreakAtRisk() = runGlanceAppWidgetUnitTest {
        setAppWidgetSize(StreakWidget.MEDIUM)
        setContext(ctx)
        provideComposable { StreakContent(ctx, data(5, 21, StreakStatus.AT_RISK)) }
        onNode(hasText("ещё не занимались")).assertExists()
    }

    @Test fun brokenStreak() = runGlanceAppWidgetUnitTest {
        setAppWidgetSize(StreakWidget.MEDIUM)
        setContext(ctx)
        provideComposable { StreakContent(ctx, data(0, 21, StreakStatus.BROKEN)) }
        onNode(hasText("СЕРИЯ ПРЕРВАНА")).assertExists()
        onNode(hasText("Лучшая серия: 21 день")).assertExists()
    }

    @Test fun largeStreakShowsCalendarStats() = runGlanceAppWidgetUnitTest {
        setAppWidgetSize(DpSize(260.dp, 280.dp))
        setContext(ctx)
        provideComposable { StreakContent(ctx, data(3, 3, StreakStatus.DONE_TODAY)) }
        onNode(hasText("Всего дней с занятиями: 30")).assertExists()
    }

    @Test fun mainWidgetShowsLessonAndButtons() = runGlanceAppWidgetUnitTest {
        setAppWidgetSize(MainWidget.MEDIUM)
        setContext(ctx)
        provideComposable { MainContent(ctx, data(7, 7, StreakStatus.DONE_TODAY)) }
        onNode(hasText("Переменные")).assertExists()
        onNode(hasText("Продолжить обучение")).assertExists()
        onNode(hasText("Задание дня")).assertExists()
        onNode(hasText("Конспект")).assertExists()
        onNode(hasText("12% курса · 40 из 424 задач")).assertExists()
    }
}
