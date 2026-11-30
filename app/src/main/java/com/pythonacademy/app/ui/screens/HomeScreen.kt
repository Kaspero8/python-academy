package com.pythonacademy.app.ui.screens

import androidx.compose.foundation.background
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
import androidx.compose.material3.Text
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

    ScrollColumn {
        val name = settings?.name.orEmpty()
        Text(if (name.isBlank()) "Привет! 👋" else "Привет, $name! 👋", style = MaterialTheme.typography.headlineSmall)

        // Прогресс и продолжение обучения
        SectionCard(container = MaterialTheme.colorScheme.primaryContainer) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                ProgressRing(s.percent / 100f, 76.dp, "${s.percent}%")
                Spacer(Modifier.width(16.dp))
                Column(Modifier.weight(1f)) {
                    Text("Уровень ${s.courseLevel} из ${s.course.levels.size}", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onPrimaryContainer)
                    Text(s.course.level(s.courseLevel)?.title ?: "", style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onPrimaryContainer)
                    Text(
                        if (s.allDone) "Курс пройден! 🎉" else "Сейчас: ${s.currentLesson.title}",
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onPrimaryContainer,
                    )
                }
            }
            Button(onClick = { nav.navigate(Routes.lesson(s.currentLesson.id)) }, modifier = Modifier.fillMaxWidth()) {
                Text(if (s.lessonsCompleted == 0) "Начать обучение" else "Продолжить обучение")
            }
        }

        // Серия
        SectionCard(onClick = { nav.navigate(Routes.STREAK) }) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(if (st.status == StreakStatus.BROKEN) "🧊" else "🔥", style = MaterialTheme.typography.displaySmall)
                Spacer(Modifier.width(12.dp))
                Column(Modifier.weight(1f)) {
                    Text(
                        "${st.current} ${StreakCalculator.daysWord(st.current)} подряд",
                        style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold,
                        color = if (st.current > 0) FireOrange else MaterialTheme.colorScheme.onSurface,
                    )
                    Text("Рекорд: ${st.longest} • заморозок: ${s.freezes}", style = MaterialTheme.typography.bodyMedium)
                    Text(
                        when (st.status) {
                            StreakStatus.DONE_TODAY -> "✅ Сегодня серия продлена"
                            StreakStatus.AT_RISK -> "⏳ Решите задачу или пройдите урок, чтобы продлить серию"
                            StreakStatus.BROKEN -> "Серия прервалась — начните новую сегодня"
                            StreakStatus.NONE -> "Решите первую задачу, чтобы начать серию"
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = if (st.todayDone) Success else MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }

        // Цель на сегодня
        settings?.let { set ->
            val todayMin = (s.todayStats.studySeconds / 60).toInt()
            SectionCard(title = "Цель на сегодня") {
                Text("$todayMin из ${set.minutesPerDay} мин", style = MaterialTheme.typography.bodyLarge)
                LinearProgressIndicator(progress = { (todayMin.toFloat() / set.minutesPerDay).coerceIn(0f, 1f) }, modifier = Modifier.fillMaxWidth())
                Text(
                    "Сегодня: уроков ${s.todayStats.lessons}, задач ${s.todayStats.tasks}, тестов ${s.todayStats.quizzes}",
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
                else FilledTonalButton(onClick = { nav.navigate(Routes.task(d.task.id)) }) { Text("Решить задание дня") }
            }
            DailyQuestionCard(d.question) { vm.answerDaily(it) }
        }

        // Статистика
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            StatTile("${s.lessonsCompleted}", "уроков\nпройдено", Modifier.weight(1f))
            StatTile("${s.tasksSolved}", "задач\nрешено", Modifier.weight(1f))
            StatTile("${s.quizzesPassed}", "тестов\nсдано", Modifier.weight(1f))
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            StatTile("${s.notesRewritten}", "конспектов\nпереписано", Modifier.weight(1f))
            StatTile(formatDuration(s.totalSeconds), "всего\nзанятий", Modifier.weight(1f))
            StatTile("${st.longest}", "лучшая\nсерия", Modifier.weight(1f))
        }

        // XP
        SectionCard(onClick = { nav.navigate(Routes.ACHIEVEMENTS) }) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("⭐ ${s.xpLevel.title}", style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f))
                Text("ур. ${s.xpLevel.level} • ${s.totalXp} XP", style = MaterialTheme.typography.labelLarge)
            }
            LinearProgressIndicator(progress = { s.xpLevel.progress }, modifier = Modifier.fillMaxWidth())
            Text("До следующего уровня: ${s.xpLevel.xpForNext - s.xpLevel.xpInLevel} XP", style = MaterialTheme.typography.bodySmall)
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
