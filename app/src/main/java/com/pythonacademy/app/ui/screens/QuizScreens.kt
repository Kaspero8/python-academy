package com.pythonacademy.app.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import com.pythonacademy.app.ui.components.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.pythonacademy.app.data.content.QuizQuestion
import com.pythonacademy.app.data.db.QuizResultEntity
import com.pythonacademy.app.domain.Answers
import com.pythonacademy.app.domain.Xp
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.BackTopBar
import com.pythonacademy.app.ui.components.CodeBlock
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.navigation.Routes
import com.pythonacademy.app.ui.theme.Mono
import com.pythonacademy.app.ui.theme.Success
import kotlinx.coroutines.launch
import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.builtins.serializer
import kotlinx.serialization.json.Json
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** Ответ хранится строкой: индекс варианта ("2") или введённый текст. */
fun isCorrect(q: QuizQuestion, a: String?): Boolean = when {
    a == null -> false
    q.isText -> Answers.matches(a, q.answer ?: "")
    else -> a.toIntOrNull() == q.correct
}

@Composable
fun QuizScreen(vm: AppViewModel, nav: NavHostController, lessonId: String) {
    val course by vm.course.collectAsState()
    val lesson = course?.lesson(lessonId) ?: return Loading()
    val qs = lesson.quiz
    var index by rememberSaveable { mutableIntStateOf(0) }
    val answers = remember { mutableStateListOf<String?>().apply { repeat(qs.size) { add(null) } } }
    var text by rememberSaveable(index) { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    var submitting by remember { mutableStateOf(false) }

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Тест: ${lesson.title}", { nav.popBackStack() }) }) { pad ->
        if (qs.isEmpty()) { Text("В этом уроке нет теста.", Modifier.padding(pad).padding(16.dp)); return@Scaffold }
        val q = qs[index]
        ScrollColumn(Modifier.padding(pad)) {
            LinearProgressIndicator(progress = { (index + 1f) / qs.size }, modifier = Modifier.fillMaxWidth())
            Text("Вопрос ${index + 1} из ${qs.size}", style = MaterialTheme.typography.labelLarge)
            Text(q.question, style = MaterialTheme.typography.titleMedium)
            q.code?.let { CodeBlock(it, copyable = false) }
            if (q.isText) {
                OutlinedTextField(
                    value = answers[index] ?: text, onValueChange = { text = it; answers[index] = it.ifBlank { null } },
                    label = { Text("Ваш ответ") }, textStyle = TextStyle(fontFamily = Mono, fontSize = 15.sp), modifier = Modifier.fillMaxWidth(),
                )
            } else {
                q.options.forEachIndexed { i, opt ->
                    val sel = answers[index] == i.toString()
                    Text(
                        opt,
                        modifier = Modifier.fillMaxWidth()
                            .background(if (sel) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceContainerHigh, RoundedCornerShape(12.dp))
                            .clickable { answers[index] = i.toString() }.padding(14.dp),
                        fontWeight = if (sel) FontWeight.SemiBold else FontWeight.Normal,
                    )
                }
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (index > 0) OutlinedButton(onClick = { index-- }) { Text("Назад") }
                Spacer(Modifier.weight(1f))
                if (index < qs.size - 1) {
                    Button(onClick = { index++ }, enabled = answers[index] != null) { Text("Далее") }
                } else {
                    Button(enabled = answers.all { it != null } && !submitting, onClick = {
                        submitting = true
                        scope.launch {
                            val correct = qs.indices.count { isCorrect(qs[it], answers[it]) }
                            val json = Json.encodeToString(ListSerializer(String.serializer()), answers.map { it ?: "" })
                            val wrong = qs.indices.filter { !isCorrect(qs[it], answers[it]) }.toSet()
                            val (id, _) = vm.c.progress.submitQuiz(lesson, correct, qs.size, json, wrong)
                            nav.navigate(Routes.quizResult(id)) { popUpTo(Routes.quiz(lessonId)) { inclusive = true } }
                        }
                    }) { Text("Завершить тест") }
                }
            }
            if (answers.any { it == null } && index == qs.size - 1) {
                Text("Ответьте на все вопросы: без ответа — ${answers.count { it == null }}", style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}

@Composable
fun QuizResultScreen(vm: AppViewModel, nav: NavHostController, resultId: Long) {
    val course by vm.course.collectAsState()
    var result by remember { mutableStateOf<QuizResultEntity?>(null) }
    LaunchedEffect(resultId) { result = vm.c.progress.quizResult(resultId) }
    val r = result ?: return Loading()
    val lesson = course?.lesson(r.lessonId) ?: return Loading()
    val history by vm.c.progress.observeQuizHistory(r.lessonId).collectAsState(initial = emptyList())
    val answers = remember(r) { runCatching { Json.decodeFromString(ListSerializer(String.serializer()), r.answersJson) }.getOrDefault(emptyList()) }
    val percent = if (r.total == 0) 0 else r.correct * 100 / r.total
    val passed = percent >= Xp.PASS_PERCENT
    val fmt = remember { SimpleDateFormat("d MMM, HH:mm", Locale("ru")) }

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Результат теста", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            SectionCard(container = if (passed) MaterialTheme.colorScheme.tertiaryContainer else MaterialTheme.colorScheme.secondaryContainer) {
                Text(if (passed) "🎉 Тест сдан!" else "Почти! Нужно 60%", style = MaterialTheme.typography.headlineSmall)
                Text("${r.correct} из ${r.total} • $percent%", style = MaterialTheme.typography.titleLarge)
                Text(if (passed) "Урок «${lesson.title}» засчитан." else "Перечитайте разбор ниже и попробуйте ещё раз — результат сохраняется лучший.")
            }
            Text("Разбор ответов", style = MaterialTheme.typography.titleMedium)
            lesson.quiz.forEachIndexed { i, q ->
                val a = answers.getOrNull(i)
                val ok = isCorrect(q, a)
                SectionCard {
                    Text("${if (ok) "✅" else "❌"} ${i + 1}. ${q.question}", fontWeight = FontWeight.SemiBold)
                    q.code?.let { CodeBlock(it, copyable = false) }
                    val given = if (q.isText) a.orEmpty() else a?.toIntOrNull()?.let { q.options.getOrNull(it) }.orEmpty()
                    val right = if (q.isText) q.answer.orEmpty() else q.options.getOrNull(q.correct).orEmpty()
                    Text("Ваш ответ: ${given.ifEmpty { "—" }}", color = if (ok) Success else MaterialTheme.colorScheme.error)
                    if (!ok) Text("Правильно: $right", color = Success)
                    Text(q.explanation, style = MaterialTheme.typography.bodyMedium)
                }
            }
            if (history.isNotEmpty()) {
                SectionCard(title = "История попыток") {
                    history.forEach { h ->
                        Row {
                            Text(fmt.format(Date(h.takenAt)), modifier = Modifier.weight(1f))
                            Text("${h.correct}/${h.total}", fontWeight = FontWeight.SemiBold)
                            Spacer(Modifier.width(8.dp))
                            Text(if (h.total > 0 && h.correct * 100 / h.total >= 60) "сдан" else "не сдан")
                        }
                    }
                }
            }
            Row {
                OutlinedButton(onClick = { nav.navigate(Routes.quiz(lesson.id)) { popUpTo(Routes.quizResult(resultId)) { inclusive = true } } }) { Text("Пройти ещё раз") }
                Spacer(Modifier.weight(1f))
                val next = course?.next(lesson.id)
                if (passed && next != null) Button(onClick = { nav.navigate(Routes.lesson(next.id)) { popUpTo(Routes.quizResult(resultId)) { inclusive = true } } }) { Text("Следующий урок") }
                else Button(onClick = { nav.navigate(Routes.lesson(lesson.id)) { popUpTo(Routes.quizResult(resultId)) { inclusive = true } } }) { Text("К уроку") }
            }
        }
    }
}
