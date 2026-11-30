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
import androidx.glance.Image
import androidx.glance.ImageProvider
import androidx.glance.color.ColorProvider as DayNight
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
import com.pythonacademy.app.R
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
        currentLesson = if (s.allDone) "Курс пройден!" else s.currentLesson.title,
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
private val Fire = ColorProvider(Color(0xFFFF6B1A))

/** Минималистичная палитра виджетов: белый / графитовый фон, серый второстепенный текст. */
private object W {
    val bg = DayNight(day = Color.White, night = Color(0xFF1C1C1E))
    val text = DayNight(day = Color(0xFF1D1D1F), night = Color(0xFFF2F2F7))
    val muted = DayNight(day = Color(0xFF8E8E93), night = Color(0xFF8E8E93))
    val chip = DayNight(day = Color(0xFFF2F2F7), night = Color(0xFF2C2C2E))
    val accent = DayNight(day = Color(0xFF2F6FD6), night = Color(0xFF7FAEFF))
    val green = DayNight(day = Color(0xFF248A5A), night = Color(0xFF6FD3A0))
    val dot = DayNight(day = Color(0xFFD1D1D6), night = Color(0xFF48484A))
}

@Composable
private fun Emoji(res: Int, size: androidx.compose.ui.unit.Dp) {
    Image(provider = ImageProvider(res), contentDescription = null, modifier = GlanceModifier.size(size))
}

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
internal fun MainContent(context: Context, d: WidgetData) {
    val size = LocalSize.current
    Column(
        modifier = GlanceModifier.fillMaxSize().background(W.bg).cornerRadius(24.dp).padding(14.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, modifier = GlanceModifier.fillMaxWidth()) {
            Emoji(R.drawable.emoji_snake, 18.dp)
            Spacer(GlanceModifier.width(6.dp))
            Text("Python Academy", style = TextStyle(color = W.text, fontWeight = FontWeight.Bold, fontSize = 13.sp), modifier = GlanceModifier.defaultWeight(), maxLines = 1)
            Emoji(if (d.streak.status == StreakStatus.BROKEN) R.drawable.emoji_ice else R.drawable.emoji_fire, 18.dp)
            Spacer(GlanceModifier.width(3.dp))
            Text("${d.streak.current}", style = TextStyle(color = if (d.streak.current > 0) Fire else W.muted, fontWeight = FontWeight.Bold, fontSize = 14.sp))
        }
        Spacer(GlanceModifier.height(10.dp))
        Text("УРОВЕНЬ ${d.courseLevel} · ${d.levelTitle.uppercase()}", style = TextStyle(color = W.muted, fontSize = 10.sp, fontWeight = FontWeight.Medium), maxLines = 1)
        Text(d.currentLesson, style = TextStyle(color = W.text, fontWeight = FontWeight.Bold, fontSize = 15.sp), maxLines = 1)
        Spacer(GlanceModifier.height(8.dp))
        LinearProgressIndicator(
            progress = d.percent / 100f,
            modifier = GlanceModifier.fillMaxWidth().height(5.dp).cornerRadius(3.dp),
            color = W.accent, backgroundColor = W.chip,
        )
        Spacer(GlanceModifier.height(4.dp))
        Text(
            "${d.percent}% курса · ${d.tasksSolved} из ${d.totalTasks} задач",
            style = TextStyle(color = W.muted, fontSize = 11.sp), maxLines = 1,
        )
        Spacer(GlanceModifier.height(10.dp))
        WidgetButton("Продолжить обучение", W.accent, White, open(context, "continue"))
        if (size.height >= MainWidget.MEDIUM.height) {
            Spacer(GlanceModifier.height(6.dp))
            Row(modifier = GlanceModifier.fillMaxWidth()) {
                Box(GlanceModifier.defaultWeight()) {
                    WidgetButton(if (d.dailyTaskSolved) "Задание дня ✓" else "Задание дня", W.chip, W.text, open(context, "daily"), R.drawable.emoji_star)
                }
                Spacer(GlanceModifier.width(6.dp))
                Box(GlanceModifier.defaultWeight()) {
                    WidgetButton("Конспект", W.chip, W.text, open(context, "note"), R.drawable.emoji_memo)
                }
            }
        }
        if (size.height >= MainWidget.LARGE.height && d.question != null) {
            Spacer(GlanceModifier.height(10.dp))
            QuestionBlock(d.question)
        }
    }
}

@Composable
private fun WidgetButton(text: String, bg: ColorProvider, fg: ColorProvider, onClick: androidx.glance.action.Action, icon: Int? = null) {
    Box(
        modifier = GlanceModifier.fillMaxWidth().height(38.dp).background(bg).cornerRadius(19.dp).clickable(onClick),
        contentAlignment = Alignment.Center,
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            if (icon != null) {
                Emoji(icon, 16.dp)
                Spacer(GlanceModifier.width(5.dp))
            }
            Text(text, style = TextStyle(color = fg, fontWeight = FontWeight.Medium, fontSize = 13.sp, textAlign = TextAlign.Center), maxLines = 1)
        }
    }
}

@Composable
private fun QuestionBlock(q: DailyQuestion) {
    val c = GlanceTheme.colors
    Column(modifier = GlanceModifier.fillMaxWidth().background(W.chip).cornerRadius(16.dp).padding(10.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Emoji(R.drawable.emoji_question, 14.dp)
            Spacer(GlanceModifier.width(4.dp))
            Text("Вопрос дня", style = TextStyle(color = W.accent, fontWeight = FontWeight.Bold, fontSize = 11.sp))
        }
        Text(q.question.question, style = TextStyle(color = W.text, fontSize = 12.sp), maxLines = 3)
        q.question.code?.let {
            Text(it.lines().take(4).joinToString("\n"), style = TextStyle(color = W.muted, fontSize = 11.sp, fontFamily = androidx.glance.text.FontFamily.Monospace), maxLines = 4)
        }
        Spacer(GlanceModifier.height(4.dp))
        val letters = listOf("A", "B", "C", "D")
        q.options.forEachIndexed { pos, (orig, text) ->
            val isCorrect = orig == q.question.correct
            val isChosen = q.chosen == orig
            val bg = when {
                !q.answered -> W.bg
                isCorrect -> ColorProvider(Color(0xFF248A5A))
                isChosen -> ColorProvider(Color(0xFFD64545))
                else -> W.bg
            }
            val fg = if (q.answered && (isCorrect || isChosen)) White else W.text
            val mod = GlanceModifier.fillMaxWidth().background(bg).cornerRadius(10.dp).padding(horizontal = 8.dp, vertical = 5.dp)
            Box(
                modifier = if (q.answered) mod else mod.clickable(actionRunCallback<AnswerAction>(actionParametersOf(AnswerAction.POSITION to pos))),
            ) {
                Text("${letters[pos]}) $text", style = TextStyle(color = fg, fontSize = 12.sp), maxLines = 2)
            }
            Spacer(GlanceModifier.height(3.dp))
        }
        if (q.answered) {
            Row(verticalAlignment = Alignment.Top) {
                Emoji(if (q.correct == true) R.drawable.emoji_check else R.drawable.emoji_cross, 14.dp)
                Spacer(GlanceModifier.width(4.dp))
                Text(
                    (if (q.correct == true) "Верно! " else "Неверно. ") + q.question.explanation,
                    style = TextStyle(color = W.text, fontSize = 11.sp), maxLines = 4,
                )
            }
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
internal fun StreakContent(context: Context, d: WidgetData) {
    val size = LocalSize.current
    val st = d.streak
    val broken = st.status == StreakStatus.BROKEN
    val fireRes = if (broken) R.drawable.emoji_ice else R.drawable.emoji_fire
    val numberColor = if (broken || st.current == 0) W.muted else Fire
    val wide = size.width >= StreakWidget.MEDIUM.width
    val large = wide && size.height >= StreakWidget.LARGE.height
    val label = if (broken) "серия прервана" else "${StreakCalculator.daysWord(st.current)} подряд"
    Column(
        modifier = GlanceModifier.fillMaxSize().background(W.bg).cornerRadius(24.dp).padding(14.dp)
            .clickable(open(context, "streak")),
        horizontalAlignment = if (wide) Alignment.Start else Alignment.CenterHorizontally,
        verticalAlignment = if (large) Alignment.Top else Alignment.CenterVertically,
    ) {
        if (!wide) {
            // Маленький: огонёк и число.
            Emoji(fireRes, 46.dp)
            Text("${st.current}", style = TextStyle(color = numberColor, fontWeight = FontWeight.Bold, fontSize = 30.sp))
            Text(label, style = TextStyle(color = W.muted, fontSize = 11.sp, textAlign = TextAlign.Center), maxLines = 1)
        } else {
            // Средний и большой: огонёк, серия, рекорд и статус сегодняшнего дня.
            Row(verticalAlignment = Alignment.CenterVertically, modifier = GlanceModifier.fillMaxWidth()) {
                Emoji(fireRes, if (large) 64.dp else 56.dp)
                Spacer(GlanceModifier.width(12.dp))
                Column(modifier = GlanceModifier.defaultWeight()) {
                    Text("${st.current}", style = TextStyle(color = numberColor, fontWeight = FontWeight.Bold, fontSize = if (large) 40.sp else 36.sp))
                    Text(label.uppercase(), style = TextStyle(color = W.text, fontWeight = FontWeight.Bold, fontSize = 11.sp), maxLines = 1)
                }
            }
            Spacer(GlanceModifier.height(8.dp))
            Text(
                if (broken) "Лучшая серия: ${st.longest} ${StreakCalculator.daysWord(st.longest)}" else "Рекорд: ${st.longest} ${StreakCalculator.daysWord(st.longest)}",
                style = TextStyle(color = W.muted, fontSize = 12.sp), maxLines = 1,
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Сегодня: ", style = TextStyle(color = W.muted, fontSize = 12.sp))
                Text(
                    when (st.status) {
                        StreakStatus.DONE_TODAY -> "выполнено ✓"
                        StreakStatus.BROKEN -> "начните новую серию"
                        else -> "ещё не занимались"
                    },
                    style = TextStyle(color = if (st.todayDone) W.green else W.text, fontSize = 12.sp, fontWeight = FontWeight.Medium), maxLines = 1,
                )
            }
            if (large) {
                Spacer(GlanceModifier.height(10.dp))
                StreakCalendar(d)
                Spacer(GlanceModifier.height(6.dp))
                Text(
                    "Всего дней с занятиями: ${st.totalActiveDays}",
                    style = TextStyle(color = W.muted, fontSize = 11.sp), maxLines = 1,
                )
            }
        }
    }
}

@Composable
private fun StreakCalendar(d: WidgetData) {
    // Последние 4 недели, неделя начинается с понедельника. Огонёк — день с занятием.
    val todayDate = java.time.LocalDate.ofEpochDay(d.today)
    val lastSunday = todayDate.plusDays((7 - todayDate.dayOfWeek.value).toLong())
    val start = lastSunday.minusDays(27).toEpochDay()
    Row(modifier = GlanceModifier.fillMaxWidth()) {
        listOf("П", "В", "С", "Ч", "П", "С", "В").forEach {
            Text(it, style = TextStyle(color = W.muted, fontSize = 10.sp, textAlign = TextAlign.Center), modifier = GlanceModifier.defaultWeight())
        }
    }
    for (week in 0 until 4) {
        Row(modifier = GlanceModifier.fillMaxWidth().padding(vertical = 2.dp)) {
            for (dow in 0 until 7) {
                val day = start + week * 7 + dow
                Box(modifier = GlanceModifier.defaultWeight().height(22.dp), contentAlignment = Alignment.Center) {
                    when {
                        day > d.today -> Box(GlanceModifier.size(4.dp).background(W.chip).cornerRadius(2.dp)) {}
                        day in d.activeDays -> Emoji(R.drawable.emoji_fire, 18.dp)
                        day in d.frozenDays -> Emoji(R.drawable.emoji_snowflake, 16.dp)
                        day == d.today -> Box(GlanceModifier.size(10.dp).background(W.accent).cornerRadius(5.dp)) {}
                        else -> Box(GlanceModifier.size(6.dp).background(W.dot).cornerRadius(3.dp)) {}
                    }
                }
            }
        }
    }
}

class StreakWidgetReceiver : GlanceAppWidgetReceiver() {
    override val glanceAppWidget: GlanceAppWidget = StreakWidget()
}
