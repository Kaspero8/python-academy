package com.pythonacademy.app.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.pythonacademy.app.data.db.ReviewItemEntity
import com.pythonacademy.app.domain.Spaced
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.BackTopBar
import com.pythonacademy.app.ui.components.CodeBlock
import com.pythonacademy.app.ui.components.Emoji
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.components.Text
import com.pythonacademy.app.ui.navigation.Routes
import com.pythonacademy.app.ui.theme.Mono
import com.pythonacademy.app.ui.theme.Success
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch

/**
 * «Повторение»: вопросы тестов, где была ошибка, и задачи, решение которых пришлось
 * подсмотреть. Каждая возвращается через 1, 3 и 7 дней.
 */
@Composable
fun ReviewScreen(vm: AppViewModel, nav: NavHostController) {
    val course by vm.course.collectAsState()
    val summary by vm.summary.collectAsState()
    val today = summary?.today ?: return Loading()
    val c = course ?: return Loading()
    // Список фиксируется при открытии экрана: после ответа карточка остаётся с разбором.
    val items = remember { mutableStateListOf<ReviewItemEntity>() }
    var loaded by remember { mutableStateOf(false) }
    val results = remember { mutableStateMapOf<String, Boolean>() }
    val scope = rememberCoroutineScope()
    LaunchedEffect(today) {
        items.clear()
        items.addAll(vm.c.progress.observeDueReviews(today).first())
        loaded = true
    }
    val due by vm.c.progress.observeDueReviews(today).collectAsState(initial = emptyList())
    val dueKeys = due.map { it.key }.toSet()

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Повторение", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            if (!loaded) return@ScrollColumn
            if (items.isEmpty()) {
                SectionCard {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        Emoji("🎉", 40.dp)
                        Text("На сегодня повторять нечего. Ошибки из тестов и подсмотренные решения появятся здесь через день.")
                    }
                }
                return@ScrollColumn
            }
            Text(
                "Ошибки возвращаются через 1, 3 и 7 дней. Три верных ответа подряд — и тема закреплена.",
                style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            items.forEach { item ->
                val lesson = c.lesson(item.lessonId) ?: return@forEach
                when (item.kind) {
                    "quiz" -> {
                        val q = lesson.quiz.getOrNull(item.ref.toIntOrNull() ?: -1) ?: return@forEach
                        var answer by remember(item.key) { mutableStateOf<String?>(null) }
                        val result = results[item.key]
                        SectionCard {
                            Text("${lesson.title} · ${Spaced.stageLabel(item.stage)}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text(q.question, style = MaterialTheme.typography.titleMedium)
                            q.code?.let { CodeBlock(it, copyable = false) }
                            if (q.isText) {
                                OutlinedTextField(
                                    answer.orEmpty(), { if (result == null) answer = it }, label = { Text("Ваш ответ") },
                                    textStyle = TextStyle(fontFamily = Mono, fontSize = 15.sp), modifier = Modifier.fillMaxWidth(), readOnly = result != null,
                                )
                            } else {
                                q.options.forEachIndexed { i, opt ->
                                    val sel = answer == i.toString()
                                    val bg = when {
                                        result != null && i == q.correct -> Success.copy(alpha = 0.18f)
                                        result == false && sel -> MaterialTheme.colorScheme.errorContainer
                                        sel -> MaterialTheme.colorScheme.primaryContainer
                                        else -> MaterialTheme.colorScheme.surfaceContainerHigh
                                    }
                                    Text(
                                        opt,
                                        modifier = Modifier.fillMaxWidth().background(bg, RoundedCornerShape(14.dp))
                                            .clickable(enabled = result == null) { answer = i.toString() }.padding(14.dp),
                                        fontWeight = if (sel) FontWeight.SemiBold else FontWeight.Normal,
                                    )
                                }
                            }
                            if (result == null) {
                                Button(
                                    onClick = {
                                        val ok = isCorrect(q, answer)
                                        results[item.key] = ok
                                        scope.launch { vm.c.progress.answerReview(item.key, ok) }
                                    },
                                    enabled = answer != null, modifier = Modifier.fillMaxWidth(),
                                ) { Text("Проверить") }
                            } else {
                                Text(if (result) "✅ Верно! Следующий повтор позже." else "❌ Пока нет — вопрос вернётся завтра.", fontWeight = FontWeight.SemiBold)
                                if (!result && q.isText) Text("Правильно: ${q.answer.orEmpty()}", color = Success)
                                Text(q.explanation, style = MaterialTheme.typography.bodyMedium)
                            }
                        }
                    }
                    "task" -> {
                        val t = c.task(item.ref) ?: return@forEach
                        val solvedAgain = item.key !in dueKeys
                        SectionCard {
                            Text("${lesson.title} · ${Spaced.stageLabel(item.stage)}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Text("🧠 ${t.title}", style = MaterialTheme.typography.titleMedium)
                            Text("Вы смотрели решение этой задачи. Решите её заново сами, не подглядывая.", style = MaterialTheme.typography.bodyMedium)
                            if (solvedAgain) Text("✅ Решено заново", color = Success, fontWeight = FontWeight.SemiBold)
                            else FilledTonalButton(onClick = { nav.navigate(Routes.task(t.id)) }) { Text("Решить заново") }
                        }
                    }
                }
            }
        }
    }
}
