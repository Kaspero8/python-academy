package com.pythonacademy.app.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material3.Icon
import androidx.compose.runtime.remember
import androidx.compose.ui.graphics.StrokeCap
import com.pythonacademy.app.ui.components.Emoji
import com.pythonacademy.app.ui.components.plural
import com.pythonacademy.app.ui.theme.PythonYellowDark
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import com.pythonacademy.app.ui.components.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.navigation.NavHostController
import com.pythonacademy.app.domain.DailyQuestion
import com.pythonacademy.app.domain.StreakCalculator
import com.pythonacademy.app.domain.StreakStatus
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.CodeBlock
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.ProgressRing
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.components.StatTile
import com.pythonacademy.app.ui.components.formatDuration
import com.pythonacademy.app.ui.navigation.Routes
import com.pythonacademy.app.ui.theme.ErrorRed
import com.pythonacademy.app.ui.theme.FireOrange
import com.pythonacademy.app.ui.theme.Success

@Composable
fun HomeScreen(vm: AppViewModel, nav: NavHostController) {
    val summary by vm.summary.collectAsState()
    val settings by vm.settings.collectAsState()
    val daily by vm.daily.collectAsState()
    val s = summary ?: return Loading()
    val st = s.streak
    val dueReviews by vm.c.progress.observeDueReviews(s.today).collectAsState(initial = emptyList())

    ScrollColumn {
        // Заголовок: дата и приветствие крупным шрифтом.
        val date = remember(s.today) {
            val d = LocalDate.ofEpochDay(s.today)
            d.format(DateTimeFormatter.ofPattern("EEEE, d MMMM", Locale("ru"))).replaceFirstChar { it.uppercase() }
        }
        Column {
            Text(date.uppercase(), style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            val name = settings?.name.orEmpty()
            Text(if (name.isBlank()) "Привет 👋" else "Привет, $name 👋", style = MaterialTheme.typography.headlineMedium)
        }

        // Огонёк серии: большое число, подпись и неделя.
        SectionCard(onClick = { nav.navigate(Routes.STREAK) }) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Emoji(if (st.status == StreakStatus.BROKEN) "🧊" else "🔥", 56.dp)
                Spacer(Modifier.width(14.dp))
                Column(Modifier.weight(1f)) {
                    Text(
                        "${st.current}",
                        style = MaterialTheme.typography.displaySmall,
                        color = if (st.current > 0) FireOrange else MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Text(
                        if (st.status == StreakStatus.BROKEN) "серия прервана" else "${StreakCalculator.daysWord(st.current)} подряд",
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                Column(horizontalAlignment = Alignment.End) {
                    StatusPill(st.todayDone)
                    Spacer(Modifier.height(6.dp))
                    Text("Рекорд ${st.longest}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            WeekStrip(s.today, s.days.filter { it.active }.map { it.day }.toSet(), s.days.filter { it.frozen }.map { it.day }.toSet())
        }

        // Продолжить обучение
        SectionCard {
            Row(verticalAlignment = Alignment.CenterVertically) {
                ProgressRing(s.percent / 100f, 64.dp, "${s.percent}%")
                Spacer(Modifier.width(16.dp))
                Column(Modifier.weight(1f)) {
                    Text("Уровень ${s.courseLevel} · ${s.course.level(s.courseLevel)?.title ?: ""}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                    Text(if (s.allDone) "Курс пройден 🎉" else s.currentLesson.title, style = MaterialTheme.typography.titleMedium)
                    Text("${s.lessonsCompleted} из ${s.course.lessons.size} уроков", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            Button(onClick = { nav.navigate(Routes.lesson(s.currentLesson.id)) }, modifier = Modifier.fillMaxWidth().height(48.dp)) {
                Text(if (s.lessonsCompleted == 0) "Начать обучение" else "Продолжить")
            }
        }

        // Повторение ошибок
        if (dueReviews.isNotEmpty()) {
            SectionCard(onClick = { nav.navigate(Routes.REVIEW) }) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Emoji("🧠", 36.dp)
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text("Повторение", style = MaterialTheme.typography.titleMedium)
                        Text("${dueReviews.size} ${plural(dueReviews.size, "вопрос", "вопроса", "вопросов")} на сегодня", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, null, tint = MaterialTheme.colorScheme.outline)
                }
            }
        }

        // Цель на сегодня
        settings?.let { set ->
            val todayMin = (s.todayStats.studySeconds / 60).toInt()
            SectionCard {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Цель на сегодня", style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f))
                    Text("$todayMin / ${set.minutesPerDay} мин", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                }
                LinearProgressIndicator(
                    progress = { (todayMin.toFloat() / set.minutesPerDay).coerceIn(0f, 1f) },
                    modifier = Modifier.fillMaxWidth().height(6.dp), strokeCap = StrokeCap.Round,
                    trackColor = MaterialTheme.colorScheme.surfaceContainerHigh, drawStopIndicator = {},
                )
                Text(
                    "Уроков ${s.todayStats.lessons} · задач ${s.todayStats.tasks} · тестов ${s.todayStats.quizzes}",
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }

        // Задание и вопрос дня
        daily?.let { d ->
            SectionCard(title = "⭐ Задание дня") {
                Text(d.task.title, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Medium)
                Text("Из урока «${d.taskLessonTitle}»", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                if (d.taskSolved) Text("✅ Выполнено сегодня", color = Success)
                else FilledTonalButton(onClick = { nav.navigate(Routes.task(d.task.id)) }) { Text("Решить") }
            }
            DailyQuestionCard(d.question) { vm.answerDaily(it) }
        }

        // Статистика
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            StatTile("${s.lessonsCompleted}", "уроков", Modifier.weight(1f))
            StatTile("${s.tasksSolved}", "задач", Modifier.weight(1f))
            StatTile("${s.quizzesPassed}", "тестов", Modifier.weight(1f))
        }
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            StatTile("${s.notesRewritten}", "конспектов", Modifier.weight(1f))
            StatTile(formatDuration(s.totalSeconds), "занятий", Modifier.weight(1f))
            StatTile("${st.longest}", "рекорд серии", Modifier.weight(1f))
        }

        // XP
        SectionCard(onClick = { nav.navigate(Routes.ACHIEVEMENTS) }) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("⭐ ${s.xpLevel.title}", style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f))
                Text("${s.totalXp} XP", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.secondary)
            }
            LinearProgressIndicator(
                progress = { s.xpLevel.progress }, modifier = Modifier.fillMaxWidth().height(6.dp), strokeCap = StrokeCap.Round,
                color = PythonYellowDark, trackColor = MaterialTheme.colorScheme.surfaceContainerHigh, drawStopIndicator = {},
            )
            Text("Уровень ${s.xpLevel.level} · до следующего ${s.xpLevel.xpForNext - s.xpLevel.xpInLevel} XP", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun StatusPill(done: Boolean) {
    val bg = if (done) Success.copy(alpha = 0.14f) else FireOrange.copy(alpha = 0.14f)
    val fg = if (done) Success else FireOrange
    Text(
        if (done) "Сегодня ✓" else "Сегодня ещё нет",
        style = MaterialTheme.typography.labelMedium, color = fg,
        modifier = Modifier.background(bg, RoundedCornerShape(50)).padding(horizontal = 10.dp, vertical = 4.dp),
    )
}

/** Текущая неделя (пн–вс): огонёк — день с занятием, снежинка — день спасён заморозкой. */
@Composable
fun WeekStrip(today: Long, active: Set<Long>, frozen: Set<Long>) {
    val monday = today - LocalDate.ofEpochDay(today).dayOfWeek.value + 1
    val names = listOf("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс")
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        for (i in 0 until 7) {
            val day = monday + i
            Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text(names[i], style = MaterialTheme.typography.labelSmall, color = if (day == today) MaterialTheme.colorScheme.onSurface else MaterialTheme.colorScheme.onSurfaceVariant)
                Box(
                    Modifier.size(34.dp).background(
                        if (day == today) MaterialTheme.colorScheme.surfaceContainerHigh else Color.Transparent, CircleShape,
                    ),
                    contentAlignment = Alignment.Center,
                ) {
                    when {
                        day in active -> Emoji("🔥", 22.dp)
                        day in frozen -> Emoji("❄", 20.dp)
                        else -> Box(Modifier.size(6.dp).background(MaterialTheme.colorScheme.outline.copy(alpha = if (day > today) 0.3f else 0.7f), CircleShape))
                    }
                }
            }
        }
    }
}

@Composable
fun DailyQuestionCard(q: DailyQuestion, onAnswer: (Int) -> Unit) {
    SectionCard(title = "❓ Вопрос дня") {
        Text(q.question.question, style = MaterialTheme.typography.bodyLarge)
        q.question.code?.let { CodeBlock(it, copyable = false) }
        val letters = listOf("A", "B", "C", "D")
        q.options.forEachIndexed { pos, (orig, text) ->
            val isCorrect = orig == q.question.correct
            val isChosen = q.chosen == orig
            val bg = when {
                !q.answered -> MaterialTheme.colorScheme.surfaceContainerHigh
                isCorrect -> Success
                isChosen -> ErrorRed
                else -> MaterialTheme.colorScheme.surfaceContainerHigh
            }
            val fg = if (q.answered && (isCorrect || isChosen)) Color.White else MaterialTheme.colorScheme.onSurface
            Text(
                "${letters[pos]})  $text",
                color = fg,
                modifier = Modifier.fillMaxWidth().background(bg, RoundedCornerShape(10.dp))
                    .clickable(enabled = !q.answered) { onAnswer(pos) }.padding(12.dp),
            )
        }
        if (q.answered) {
            Text(if (q.correct == true) "✅ Верно! +5 XP" else "❌ Неверно", fontWeight = FontWeight.Bold)
            Text(q.question.explanation, style = MaterialTheme.typography.bodyMedium)
        }
        Text("Тема: ${q.lessonTitle}", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
