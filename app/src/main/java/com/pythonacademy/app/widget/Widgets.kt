package com.pythonacademy.app.widget

import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.DpSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.glance.GlanceId
import androidx.glance.GlanceModifier
import androidx.glance.GlanceTheme
import androidx.glance.LocalSize
import androidx.glance.action.ActionParameters
import androidx.glance.action.actionParametersOf
import androidx.glance.appwidget.action.actionStartActivity
import androidx.glance.action.clickable
import androidx.glance.appwidget.GlanceAppWidget
import androidx.glance.appwidget.GlanceAppWidgetManager
import androidx.glance.appwidget.GlanceAppWidgetReceiver
import androidx.glance.appwidget.LinearProgressIndicator
import androidx.glance.appwidget.SizeMode
import androidx.glance.appwidget.action.ActionCallback
import androidx.glance.appwidget.action.actionRunCallback
import androidx.glance.appwidget.cornerRadius
import androidx.glance.appwidget.provideContent
import androidx.glance.appwidget.updateAll
import androidx.glance.background
import androidx.glance.layout.Alignment
import androidx.glance.layout.Box
import androidx.glance.layout.Column
import androidx.glance.layout.Row
import androidx.glance.layout.Spacer
import androidx.glance.layout.fillMaxSize
import androidx.glance.layout.fillMaxWidth
import androidx.glance.layout.height
import androidx.glance.layout.padding
import androidx.glance.layout.size
import androidx.glance.layout.width
import androidx.glance.text.FontWeight
import androidx.glance.text.Text
import androidx.glance.text.TextAlign
import androidx.glance.text.TextStyle
import androidx.glance.unit.ColorProvider
import com.pythonacademy.app.MainActivity
import com.pythonacademy.app.container
import com.pythonacademy.app.domain.DailyQuestion
import com.pythonacademy.app.domain.StreakCalculator
import com.pythonacademy.app.domain.StreakInfo
import com.pythonacademy.app.domain.StreakStatus
import com.pythonacademy.app.ui.theme.WidgetColors

object WidgetUpdater {
    suspend fun updateAll(context: Context) {
        runCatching { MainWidget().updateAll(context) }
        runCatching { StreakWidget().updateAll(context) }
    }

    suspend fun hasWidgets(context: Context): Boolean {
        val m = GlanceAppWidgetManager(context)
        return m.getGlanceIds(MainWidget::class.java).isNotEmpty() || m.getGlanceIds(StreakWidget::class.java).isNotEmpty()
    }
}

/** Данные виджетов берутся из той же базы, что и в приложении. */
data class WidgetData(
    val levelTitle: String,
    val courseLevel: Int,
    val currentLesson: String,
    val percent: Int,
    val tasksSolved: Int,
    val totalTasks: Int,
    val streak: StreakInfo,
    val xpLevel: Int,
    val question: DailyQuestion?,
    val dailyTaskTitle: String,
    val dailyTaskSolved: Boolean,
    val activeDays: Set<Long>,
    val frozenDays: Set<Long>,
    val today: Long,
)

suspend fun loadWidgetData(context: Context): WidgetData {
    val c = context.container
    c.progress.maintainStreak()
    val s = c.progress.snapshot()
    val daily = runCatching { c.daily.today() }.getOrNull()
    return WidgetData(
        levelTitle = s.course.level(s.courseLevel)?.title ?: "",
        courseLevel = s.courseLevel,
        currentLesson = if (s.allDone) "Курс пройден! 🎉" else s.currentLesson.title,
        percent = s.percent,
        tasksSolved = s.tasksSolved,
        totalTasks = s.course.totalTasks,
        streak = s.streak,
        xpLevel = s.xpLevel.level,
        question = daily?.question,
        dailyTaskTitle = daily?.task?.title ?: "",
        dailyTaskSolved = daily?.taskSolved ?: false,
        activeDays = s.days.filter { it.active }.map { it.day }.toSet(),
        frozenDays = s.days.filter { it.frozen }.map { it.day }.toSet(),
        today = s.today,
    )
}

private fun open(context: Context, path: String) =
    actionStartActivity(
        Intent(Intent.ACTION_VIEW, Uri.parse("pythonacademy://$path"), context, MainActivity::class.java)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP),
    )

private val White = ColorProvider(Color.White)
private val Fire = ColorProvider(Color(0xFFFF7A1A))

// ============================================================ Основной виджет

class MainWidget : GlanceAppWidget() {
    companion object {
        val SMALL = DpSize(180.dp, 110.dp)
        val MEDIUM = DpSize(250.dp, 200.dp)
        val LARGE = DpSize(250.dp, 320.dp)
    }

    override val sizeMode = SizeMode.Responsive(setOf(SMALL, MEDIUM, LARGE))

    override suspend fun provideGlance(context: Context, id: GlanceId) {
        val data = loadWidgetData(context)
        provideContent {
            GlanceTheme(colors = WidgetColors.colors) { MainContent(context, data) }
        }
    }
}

@Composable
private fun MainContent(context: Context, d: WidgetData) {
    val size = LocalSize.current
    val c = GlanceTheme.colors
    Column(
        modifier = GlanceModifier.fillMaxSize().background(c.widgetBackground).cornerRadius(20.dp).padding(12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, modifier = GlanceModifier.fillMaxWidth()) {
            Text("🐍 Python Academy", style = TextStyle(color = c.primary, fontWeight = FontWeight.Bold, fontSize = 14.sp), modifier = GlanceModifier.defaultWeight())
            Text("🔥 ${d.streak.current}", style = TextStyle(color = if (d.streak.current > 0) Fire else c.onSurfaceVariant, fontWeight = FontWeight.Bold, fontSize = 14.sp))
        }
        Spacer(GlanceModifier.height(4.dp))
        Text("Уровень ${d.courseLevel}: ${d.levelTitle}", style = TextStyle(color = c.onSurfaceVariant, fontSize = 11.sp), maxLines = 1)
        Text(d.currentLesson, style = TextStyle(color = c.onSurface, fontWeight = FontWeight.Medium, fontSize = 13.sp), maxLines = 1)
        Spacer(GlanceModifier.height(6.dp))
        LinearProgressIndicator(
            progress = d.percent / 100f,
            modifier = GlanceModifier.fillMaxWidth().height(6.dp),
            color = c.primary, backgroundColor = c.surfaceVariant,
        )
        Spacer(GlanceModifier.height(2.dp))
        Text(
            "${d.percent}% курса • задач: ${d.tasksSolved}/${d.totalTasks}",
            style = TextStyle(color = c.onSurfaceVariant, fontSize = 11.sp), maxLines = 1,
        )
        Spacer(GlanceModifier.height(8.dp))
        WidgetButton("▶ Продолжить обучение", c.primary, c.onPrimary, open(context, "continue"))
        if (size.height >= MainWidget.MEDIUM.height) {
            Spacer(GlanceModifier.height(6.dp))
            Row(modifier = GlanceModifier.fillMaxWidth()) {
                Box(GlanceModifier.defaultWeight()) {
                    WidgetButton(if (d.dailyTaskSolved) "✓ Задание дня" else "⭐ Задание дня", c.secondaryContainer, c.onSecondaryContainer, open(context, "daily"))
                }
                Spacer(GlanceModifier.width(6.dp))
                Box(GlanceModifier.defaultWeight()) {
                    WidgetButton("📝 Конспект", c.secondaryContainer, c.onSecondaryContainer, open(context, "note"))
                }
            }
        }
        if (size.height >= MainWidget.LARGE.height && d.question != null) {
            Spacer(GlanceModifier.height(8.dp))
            QuestionBlock(d.question)
        }
    }
}

@Composable
private fun WidgetButton(text: String, bg: ColorProvider, fg: ColorProvider, onClick: androidx.glance.action.Action) {
    Box(
        modifier = GlanceModifier.fillMaxWidth().height(36.dp).background(bg).cornerRadius(18.dp).clickable(onClick),
        contentAlignment = Alignment.Center,
    ) {
        Text(text, style = TextStyle(color = fg, fontWeight = FontWeight.Medium, fontSize = 13.sp, textAlign = TextAlign.Center), maxLines = 1)
    }
}

@Composable
private fun QuestionBlock(q: DailyQuestion) {
    val c = GlanceTheme.colors
    Column(modifier = GlanceModifier.fillMaxWidth().background(c.surfaceVariant).cornerRadius(14.dp).padding(8.dp)) {
        Text("Вопрос дня", style = TextStyle(color = c.primary, fontWeight = FontWeight.Bold, fontSize = 11.sp))
        Text(q.question.question, style = TextStyle(color = c.onSurface, fontSize = 12.sp), maxLines = 3)
        q.question.code?.let {
            Text(it.lines().take(4).joinToString("\n"), style = TextStyle(color = c.onSurfaceVariant, fontSize = 11.sp), maxLines = 4)
        }
        Spacer(GlanceModifier.height(4.dp))
        val letters = listOf("A", "B", "C", "D")
        q.options.forEachIndexed { pos, (orig, text) ->
            val isCorrect = orig == q.question.correct
            val isChosen = q.chosen == orig
            val bg = when {
                !q.answered -> c.surface
                isCorrect -> ColorProvider(Color(0xFF2E7D32))
                isChosen -> ColorProvider(Color(0xFFC62828))
                else -> c.surface
            }
            val fg = if (q.answered && (isCorrect || isChosen)) White else c.onSurface
            val mod = GlanceModifier.fillMaxWidth().background(bg).cornerRadius(10.dp).padding(horizontal = 8.dp, vertical = 5.dp)
            Box(
                modifier = if (q.answered) mod else mod.clickable(actionRunCallback<AnswerAction>(actionParametersOf(AnswerAction.POSITION to pos))),
            ) {
                Text("${letters[pos]}) $text", style = TextStyle(color = fg, fontSize = 12.sp), maxLines = 2)
            }
            Spacer(GlanceModifier.height(3.dp))
        }
        if (q.answered) {
            Text(
                (if (q.correct == true) "✅ Верно! " else "❌ Неверно. ") + q.question.explanation,
                style = TextStyle(color = c.onSurface, fontSize = 11.sp), maxLines = 4,
            )
        }
    }
}

class AnswerAction : ActionCallback {
    companion object {
        val POSITION = ActionParameters.Key<Int>("position")
    }

    override suspend fun onAction(context: Context, glanceId: GlanceId, parameters: ActionParameters) {
        val pos = parameters[POSITION] ?: return
        context.container.daily.answer(pos)
        WidgetUpdater.updateAll(context)
    }
}

class MainWidgetReceiver : GlanceAppWidgetReceiver() {
    override val glanceAppWidget: GlanceAppWidget = MainWidget()
}

// ============================================================ Виджет серии

class StreakWidget : GlanceAppWidget() {
    companion object {
        val SMALL = DpSize(110.dp, 110.dp)
        val MEDIUM = DpSize(180.dp, 140.dp)
        val LARGE = DpSize(250.dp, 260.dp)
    }

    override val sizeMode = SizeMode.Responsive(setOf(SMALL, MEDIUM, LARGE))

    override suspend fun provideGlance(context: Context, id: GlanceId) {
        val data = loadWidgetData(context)
        provideContent {
            GlanceTheme(colors = WidgetColors.colors) { StreakContent(context, data) }
        }
    }
}

@Composable
private fun StreakContent(context: Context, d: WidgetData) {
    val size = LocalSize.current
    val c = GlanceTheme.colors
    val st = d.streak
    val broken = st.status == StreakStatus.BROKEN
    val big = size.width >= StreakWidget.MEDIUM.width && size.height >= StreakWidget.MEDIUM.height
    Column(
        modifier = GlanceModifier.fillMaxSize().background(c.widgetBackground).cornerRadius(20.dp).padding(10.dp)
            .clickable(open(context, "streak")),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            if (broken) "🧊 0" else "🔥 ${st.current}",
            style = TextStyle(color = if (broken || st.current == 0) c.onSurfaceVariant else Fire, fontWeight = FontWeight.Bold, fontSize = if (big) 34.sp else 28.sp),
        )
        Text(
            if (broken) "СЕРИЯ ПРЕРВАНА" else "${StreakCalculator.daysWord(st.current).uppercase()} ПОДРЯД",
            style = TextStyle(color = c.onSurface, fontWeight = FontWeight.Bold, fontSize = 11.sp, textAlign = TextAlign.Center),
        )
        if (big) {
            Spacer(GlanceModifier.height(4.dp))
            Text("Рекорд: ${st.longest} ${StreakCalculator.daysWord(st.longest)}", style = TextStyle(color = c.onSurfaceVariant, fontSize = 12.sp))
            val status = when (st.status) {
                StreakStatus.DONE_TODAY -> "✅ Сегодня выполнено"
                StreakStatus.AT_RISK -> "⏳ Сегодня ещё не выполнено"
                StreakStatus.BROKEN -> "Начните новую серию сегодня"
                StreakStatus.NONE -> "Решите первую задачу!"
            }
            Text(status, style = TextStyle(color = if (st.todayDone) ColorProvider(Color(0xFF2E7D32)) else c.onSurface, fontSize = 12.sp, fontWeight = FontWeight.Medium), maxLines = 1)
        } else {
            Text(if (st.todayDone) "✅ сегодня" else "⏳ сегодня", style = TextStyle(color = c.onSurfaceVariant, fontSize = 11.sp))
        }
        if (size.height >= StreakWidget.LARGE.height && size.width >= StreakWidget.LARGE.width) {
            Spacer(GlanceModifier.height(8.dp))
            StreakCalendar(d)
        }
    }
}

@Composable
private fun StreakCalendar(d: WidgetData) {
    val c = GlanceTheme.colors
    // Последние 4 недели, неделя начинается с понедельника.
    val todayDate = java.time.LocalDate.ofEpochDay(d.today)
    val lastSunday = todayDate.plusDays((7 - todayDate.dayOfWeek.value).toLong())
    val start = lastSunday.minusDays(27).toEpochDay()
    Row(modifier = GlanceModifier.fillMaxWidth()) {
        listOf("П", "В", "С", "Ч", "П", "С", "В").forEach {
            Text(it, style = TextStyle(color = c.onSurfaceVariant, fontSize = 10.sp, textAlign = TextAlign.Center), modifier = GlanceModifier.defaultWeight())
        }
    }
    for (week in 0 until 4) {
        Row(modifier = GlanceModifier.fillMaxWidth().padding(vertical = 1.dp)) {
            for (dow in 0 until 7) {
                val day = start + week * 7 + dow
                val (bg, label) = when {
                    day > d.today -> c.surface to ""
                    day in d.activeDays -> Fire to "🔥"
                    day in d.frozenDays -> ColorProvider(Color(0xFF64B5F6)) to "❄"
                    else -> c.surfaceVariant to ""
                }
                Box(modifier = GlanceModifier.defaultWeight().padding(1.dp)) {
                    Box(
                        modifier = GlanceModifier.fillMaxWidth().height(20.dp).background(bg).cornerRadius(5.dp),
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(
                            if (day == d.today && label.isEmpty()) "•" else label,
                            style = TextStyle(color = c.onSurface, fontSize = 10.sp, textAlign = TextAlign.Center),
                        )
                    }
                }
            }
        }
    }
}

class StreakWidgetReceiver : GlanceAppWidgetReceiver() {
    override val glanceAppWidget: GlanceAppWidget = StreakWidget()
}
