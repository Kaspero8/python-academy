package com.pythonacademy.app.ui.screens

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import com.pythonacademy.app.ui.components.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.navigation.NavHostController
import com.pythonacademy.app.domain.Achievements
import com.pythonacademy.app.domain.StreakCalculator
import com.pythonacademy.app.domain.StreakStatus
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.BackTopBar
import com.pythonacademy.app.ui.components.LabeledRow
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.components.StatTile
import com.pythonacademy.app.ui.components.formatDuration
import com.pythonacademy.app.ui.theme.FireOrange
import com.pythonacademy.app.ui.theme.FreezeBlue
import com.pythonacademy.app.ui.theme.Success
import java.text.SimpleDateFormat
import java.time.LocalDate
import java.time.format.TextStyle
import java.util.Date
import java.util.Locale

private val ru = Locale("ru")

@Composable
fun StatsScreen(vm: AppViewModel, nav: NavHostController) {
    val summary by vm.summary.collectAsState()
    val s = summary ?: return Loading()
    val quizzes by vm.c.progress.observeAllQuizzes().collectAsState(initial = emptyList())
    val fmt = remember { SimpleDateFormat("d MMM, HH:mm", ru) }
    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Статистика", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                StatTile("${s.percent}%", "курса", Modifier.weight(1f))
                StatTile("${s.totalXp}", "XP", Modifier.weight(1f))
                StatTile(formatDuration(s.totalSeconds), "времени", Modifier.weight(1f))
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                StatTile("${s.lessonsCompleted}/${s.course.lessons.size}", "уроков", Modifier.weight(1f))
                StatTile("${s.tasksSolved}/${s.course.totalTasks}", "задач", Modifier.weight(1f))
                StatTile("${s.quizzesPassed}", "тестов", Modifier.weight(1f))
            }
            SectionCard(title = "Последние 14 дней (минуты)") {
                val days = (13 downTo 0).map { s.today - it }
                val byDay = s.days.associateBy { it.day }
                val values = days.map { (byDay[it]?.studySeconds ?: 0) / 60f }
                val max = (values.maxOrNull() ?: 0f).coerceAtLeast(10f)
                val barColor = MaterialTheme.colorScheme.primary
                val activeColor = FireOrange
                val track = MaterialTheme.colorScheme.surfaceVariant
                Canvas(Modifier.fillMaxWidth().height(120.dp)) {
                    val w = size.width / days.size
                    days.forEachIndexed { i, d ->
                        val h = size.height * (values[i] / max)
                        drawRoundRect(track, Offset(i * w + w * 0.15f, 0f), Size(w * 0.7f, size.height), CornerRadius(6f))
                        drawRoundRect(
                            if (byDay[d]?.active == true) activeColor else barColor,
                            Offset(i * w + w * 0.15f, size.height - h), Size(w * 0.7f, h), CornerRadius(6f),
                        )
                    }
                }
                Row(Modifier.fillMaxWidth()) {
                    days.forEach { d ->
                        Text(LocalDate.ofEpochDay(d).dayOfMonth.toString(), style = MaterialTheme.typography.labelSmall, textAlign = TextAlign.Center, modifier = Modifier.weight(1f))
                    }
                }
                Text("Оранжевые столбцы — дни, засчитанные в серию.", style = MaterialTheme.typography.bodySmall)
            }
            SectionCard(title = "По уровням") {
                s.course.levels.forEach { lv ->
                    val (done, total) = s.levelProgress(lv.id)
                    Text("${lv.id}. ${lv.title} — $done/$total", style = MaterialTheme.typography.bodyMedium)
                    LinearProgressIndicator(progress = { if (total == 0) 0f else done.toFloat() / total }, modifier = Modifier.fillMaxWidth())
                }
            }
            SectionCard(title = "История тестов") {
                if (quizzes.isEmpty()) Text("Тесты ещё не проходились.")
                quizzes.take(20).forEach { q ->
                    val title = s.course.lesson(q.lessonId)?.title ?: q.lessonId
                    Row {
                        Column(Modifier.weight(1f)) {
                            Text(title, style = MaterialTheme.typography.bodyMedium)
                            Text(fmt.format(Date(q.takenAt)), style = MaterialTheme.typography.labelSmall)
                        }
                        val p = if (q.total == 0) 0 else q.correct * 100 / q.total
                        Text("$p%", fontWeight = FontWeight.Bold, color = if (p >= 60) Success else MaterialTheme.colorScheme.error)
                    }
                }
            }
            SectionCard(title = "Активность по дням") {
                val recent = s.days.filter { it.active || it.studySeconds > 0 || it.frozen }.sortedByDescending { it.day }.take(14)
                if (recent.isEmpty()) Text("Пока нет данных.")
                recent.forEach { d ->
                    val date = LocalDate.ofEpochDay(d.day)
                    LabeledRow(
                        "${date.dayOfMonth} ${date.month.getDisplayName(TextStyle.SHORT, ru)}" + if (d.frozen) " ❄" else "",
                        "уроки ${d.lessons} • задачи ${d.tasks} • тесты ${d.quizzes} • ${d.studySeconds / 60} мин",
                    )
                }
            }
        }
    }
}

@Composable
fun AchievementsScreen(vm: AppViewModel, nav: NavHostController) {
    val summary by vm.summary.collectAsState()
    val unlocked by vm.c.progress.observeAchievements().collectAsState(initial = emptyList())
    val s = summary ?: return Loading()
    val byId = unlocked.associateBy { it.id }
    val fmt = remember { SimpleDateFormat("d MMMM yyyy", ru) }
    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Достижения", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            SectionCard(container = MaterialTheme.colorScheme.primaryContainer) {
                Text("⭐ ${s.xpLevel.title}", style = MaterialTheme.typography.headlineSmall)
                Text("Уровень ${s.xpLevel.level} • всего ${s.totalXp} XP")
                LinearProgressIndicator(progress = { s.xpLevel.progress }, modifier = Modifier.fillMaxWidth())
                Text("До уровня ${s.xpLevel.level + 1}: ${s.xpLevel.xpForNext - s.xpLevel.xpInLevel} XP", style = MaterialTheme.typography.bodySmall)
            }
            SectionCard(title = "Как начисляется XP") {
                Text("Урок — 50, тест — 30 (+20 за 100%), задача — 10/20/30 по сложности, конспект — 15, задание дня — 25, вопрос дня — 5, вехи серии — бонус. Каждое действие засчитывается один раз.", style = MaterialTheme.typography.bodyMedium)
            }
            Text("Получено ${unlocked.size} из ${Achievements.all.size}", style = MaterialTheme.typography.titleMedium)
            Achievements.all.forEach { a ->
                val got = byId[a.id]
                SectionCard(container = if (got != null) MaterialTheme.colorScheme.secondaryContainer else MaterialTheme.colorScheme.surfaceContainer) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(if (got != null) a.emoji else "🔒", style = MaterialTheme.typography.headlineMedium)
                        Spacer(Modifier.width(12.dp))
                        Column(Modifier.weight(1f)) {
                            Text(a.title, style = MaterialTheme.typography.titleSmall)
                            Text(a.description, style = MaterialTheme.typography.bodySmall)
                            got?.let { Text("Получено ${fmt.format(Date(it.unlockedAt))}", style = MaterialTheme.typography.labelSmall) }
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun StreakScreen(vm: AppViewModel, nav: NavHostController) {
    val summary by vm.summary.collectAsState()
    val s = summary ?: return Loading()
    val st = s.streak
    val active = s.days.filter { it.active }.map { it.day }.toSet()
    val frozen = s.days.filter { it.frozen }.map { it.day }.toSet()
    val todayDate = LocalDate.ofEpochDay(s.today)
    var monthOffset by rememberSaveable { mutableLongStateOf(0L) }

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Серия", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
                Text(if (st.status == StreakStatus.BROKEN) "🧊" else "🔥", style = MaterialTheme.typography.displayLarge)
                Text("${st.current}", style = MaterialTheme.typography.displayMedium, fontWeight = FontWeight.Bold, color = if (st.current > 0) FireOrange else MaterialTheme.colorScheme.onSurface)
                Text("${StreakCalculator.daysWord(st.current).uppercase()} ПОДРЯД", style = MaterialTheme.typography.titleMedium)
                Text(
                    when (st.status) {
                        StreakStatus.DONE_TODAY -> "✅ Сегодня выполнено"
                        StreakStatus.AT_RISK -> "⏳ Сегодня ещё не выполнено — серия ждёт"
                        StreakStatus.BROKEN -> "Серия прервана. Начните новую сегодня!"
                        StreakStatus.NONE -> "Решите задачу, пройдите урок или тест — и серия начнётся"
                    },
                    color = if (st.todayDone) Success else MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                StatTile("${st.longest}", "рекорд", Modifier.weight(1f))
                StatTile("${st.totalActiveDays}", "активных\nдней", Modifier.weight(1f))
                StatTile("${st.missedDays}", "пропущено", Modifier.weight(1f))
                StatTile("${s.freezes}", "заморозки", Modifier.weight(1f), emoji = "❄")
            }
            StreakCalculator.nextMilestone(st.current)?.let { m ->
                SectionCard(title = "Следующая веха: $m ${StreakCalculator.daysWord(m)}") {
                    LinearProgressIndicator(progress = { st.current.toFloat() / m }, modifier = Modifier.fillMaxWidth())
                    Text("Осталось ${m - st.current} ${StreakCalculator.daysWord(m - st.current)}", style = MaterialTheme.typography.bodySmall)
                }
            }
            SectionCard(title = "Вехи") {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    StreakCalculator.MILESTONES.forEach { m ->
                        val got = st.longest >= m
                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            Text(if (got) "🔥" else "○", style = MaterialTheme.typography.titleMedium)
                            Text("$m", style = MaterialTheme.typography.labelSmall, fontWeight = if (got) FontWeight.Bold else FontWeight.Normal)
                        }
                    }
                }
            }
            // Календарь
            val month = todayDate.withDayOfMonth(1).plusMonths(monthOffset)
            SectionCard {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    IconButton(onClick = { monthOffset-- }) { Icon(Icons.AutoMirrored.Filled.KeyboardArrowLeft, "Предыдущий месяц") }
                    Text(
                        month.month.getDisplayName(TextStyle.FULL_STANDALONE, ru).replaceFirstChar { it.uppercase() } + " ${month.year}",
                        style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f), textAlign = TextAlign.Center,
                    )
                    IconButton(onClick = { if (monthOffset < 0) monthOffset++ }, enabled = monthOffset < 0) { Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, "Следующий месяц") }
                }
                MonthCalendar(month, s.today, active, frozen)
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Legend(FireOrange, "занимался")
                    Legend(FreezeBlue, "заморозка")
                    Legend(MaterialTheme.colorScheme.errorContainer, "пропуск")
                }
            }
            SectionCard(title = "Правила серии") {
                Text("• Засчитывается одно полезное действие в день: пройденный урок, решённая задача, сданный тест или задание дня. Просто открыть приложение — не считается.", style = MaterialTheme.typography.bodyMedium)
                Text("• Если пропустить целый день, серия обнуляется. Рекорд сохраняется навсегда.", style = MaterialTheme.typography.bodyMedium)
                Text("• Заморозка ❄ автоматически спасает серию за пропущенный день. Новую заморозку вы получаете за каждые 7 дней серии (максимум ${com.pythonacademy.app.domain.ProgressRepository.MAX_FREEZES}).", style = MaterialTheme.typography.bodyMedium)
                Text("• Перевод часов на телефоне не помогает «накрутить» дни: приложение сверяет время с внутренним счётчиком устройства.", style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}

@Composable
private fun Legend(color: Color, label: String) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.width(12.dp).height(12.dp).background(color, RoundedCornerShape(3.dp)))
        Spacer(Modifier.width(4.dp))
        Text(label, style = MaterialTheme.typography.labelSmall)
    }
}

@Composable
fun MonthCalendar(month: LocalDate, today: Long, active: Set<Long>, frozen: Set<Long>) {
    val first = month.withDayOfMonth(1)
    val offset = first.dayOfWeek.value - 1
    val days = month.lengthOfMonth()
    val firstActive = active.minOrNull()
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row {
            listOf("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс").forEach {
                Text(it, style = MaterialTheme.typography.labelSmall, textAlign = TextAlign.Center, modifier = Modifier.weight(1f))
            }
        }
        val cells = offset + days
        val rows = (cells + 6) / 7
        for (r in 0 until rows) {
            Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                for (cIdx in 0 until 7) {
                    val dayNum = r * 7 + cIdx - offset + 1
                    Box(Modifier.weight(1f).aspectRatio(1f), contentAlignment = Alignment.Center) {
                        if (dayNum in 1..days) {
                            val d = first.plusDays((dayNum - 1).toLong()).toEpochDay()
                            val bg = when {
                                d in active -> FireOrange
                                d in frozen -> FreezeBlue
                                firstActive != null && d in firstActive until today -> MaterialTheme.colorScheme.errorContainer
                                else -> MaterialTheme.colorScheme.surfaceContainerHigh
                            }
                            Box(
                                Modifier.fillMaxWidth().aspectRatio(1f).background(bg, RoundedCornerShape(8.dp))
                                    .let { if (d == today) it.padding(1.dp) else it },
                                contentAlignment = Alignment.Center,
                            ) {
                                Text(
                                    "$dayNum", style = MaterialTheme.typography.labelMedium,
                                    fontWeight = if (d == today) FontWeight.Bold else FontWeight.Normal,
                                    color = if (d in active || d in frozen) Color.White else MaterialTheme.colorScheme.onSurface,
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}
