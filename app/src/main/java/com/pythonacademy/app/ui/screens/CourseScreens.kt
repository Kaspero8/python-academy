package com.pythonacademy.app.ui.screens

import android.content.Intent
import android.net.Uri
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.ExpandLess
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material.icons.filled.PlayCircle
import androidx.compose.material.icons.filled.RadioButtonUnchecked
import androidx.compose.material.icons.filled.Rocket
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.ListItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import com.pythonacademy.app.ui.components.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.navigation.NavHostController
import com.pythonacademy.app.data.content.CodeExample
import com.pythonacademy.app.data.python.RunResult
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.BackTopBar
import com.pythonacademy.app.ui.components.CodeBlock
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.OutputBlock
import com.pythonacademy.app.ui.components.RichText
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.navigation.Routes
import com.pythonacademy.app.ui.theme.Success
import kotlinx.coroutines.launch

@Composable
fun CourseScreen(vm: AppViewModel, nav: NavHostController) {
    val summary by vm.summary.collectAsState()
    val s = summary ?: return Loading()
    var expanded by rememberSaveable { mutableStateOf(s.courseLevel) }
    LazyColumn(Modifier.fillMaxSize(), contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Программа курса", style = MaterialTheme.typography.headlineSmall, modifier = Modifier.weight(1f))
                IconButton(onClick = { nav.navigate(Routes.SEARCH) }) { Icon(Icons.Default.Search, "Поиск по курсу") }
            }
        }
        items(s.course.levels, key = { it.id }) { level ->
            val (done, total) = s.levelProgress(level.id)
            SectionCard(onClick = { expanded = if (expanded == level.id) -1 else level.id }) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Уровень ${level.id}", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                        Text(level.title, style = MaterialTheme.typography.titleMedium)
                    }
                    Text("$done/$total", style = MaterialTheme.typography.labelLarge)
                    Icon(if (expanded == level.id) Icons.Default.ExpandLess else Icons.Default.ExpandMore, null)
                }
                LinearProgressIndicator(progress = { if (total == 0) 0f else done.toFloat() / total }, modifier = Modifier.fillMaxWidth())
                AnimatedVisibility(expanded == level.id) {
                    Column {
                        Text(level.description, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Spacer(Modifier.padding(top = 4.dp))
                        level.lessons.forEachIndexed { i, lesson ->
                            val lp = s.lessons[lesson.id]
                            val solved = lesson.tasks.count { s.tasks[it.id]?.solved == true }
                            val isCurrent = lesson.id == s.currentLesson.id
                            ListItem(
                                modifier = Modifier.clickable { nav.navigate(Routes.lesson(lesson.id)) },
                                leadingContent = {
                                    Icon(
                                        when {
                                            lp?.completed == true -> Icons.Default.CheckCircle
                                            isCurrent -> Icons.Default.PlayCircle
                                            lesson.isProject -> Icons.Default.Rocket
                                            else -> Icons.Default.RadioButtonUnchecked
                                        },
                                        null,
                                        tint = when {
                                            lp?.completed == true -> Success
                                            isCurrent -> MaterialTheme.colorScheme.primary
                                            else -> MaterialTheme.colorScheme.outline
                                        },
                                    )
                                },
                                headlineContent = { Text("${i + 1}. ${lesson.title}", fontWeight = if (isCurrent) FontWeight.SemiBold else FontWeight.Normal) },
                                supportingContent = { Text("${lesson.minutes} мин • задачи $solved/${lesson.tasks.size}" + (if ((lp?.bestQuizPercent ?: 0) > 0) " • тест ${lp!!.bestQuizPercent}%" else "")) },
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun LessonScreen(vm: AppViewModel, nav: NavHostController, lessonId: String) {
    val summary by vm.summary.collectAsState()
    val s = summary ?: return Loading()
    val lesson = s.course.lesson(lessonId) ?: return Loading()
    val lp = s.lessons[lessonId]
    val solved = lesson.tasks.count { s.tasks[it.id]?.solved == true }
    val note = s.notes[lessonId]
    val context = LocalContext.current
    LaunchedEffect(lessonId) { vm.c.progress.openLesson(lesson) }

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Урок", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            Text("Уровень ${lesson.levelId} • ${lesson.minutes} мин" + if (lesson.isProject) " • проект" else "", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
            Text(lesson.title, style = MaterialTheme.typography.headlineSmall)
            if (lesson.summary.isNotBlank()) Text(lesson.summary, style = MaterialTheme.typography.bodyLarge)
            if (lp?.completed == true) Text("✅ Урок пройден", color = Success, fontWeight = FontWeight.SemiBold)

            Step(1, "Теория и примеры", if (lp?.theoryRead == true) "прочитано" else "${lesson.examples.size} примеров с разбором", lp?.theoryRead == true) {
                nav.navigate(Routes.theory(lessonId))
            }
            Step(2, "Конспект в тетрадь", when (note?.status) { 2 -> "переписан"; 1 -> "переписывается"; else -> "5–10 минут" }, note?.status == 2) {
                nav.navigate(Routes.note(lessonId))
            }
            Step(3, "Практика", "решено $solved из ${lesson.tasks.size}", solved == lesson.tasks.size && solved > 0) {
                nav.navigate(Routes.practice(lessonId))
            }
            Step(4, "Тест по теме", if ((lp?.bestQuizPercent ?: 0) > 0) "лучший результат ${lp!!.bestQuizPercent}%" else "${lesson.quiz.size} вопросов • нужно 60%", (lp?.bestQuizPercent ?: 0) >= 60) {
                nav.navigate(Routes.quiz(lessonId))
            }
            if (lp?.completed == true) {
                s.course.next(lessonId)?.let { next ->
                    Button(onClick = { nav.navigate(Routes.lesson(next.id)) { popUpTo(Routes.lesson(lessonId)) { inclusive = true } } }, modifier = Modifier.fillMaxWidth()) {
                        Text("Следующий урок: ${next.title}")
                    }
                }
            }
            if (lesson.sources.isNotEmpty()) {
                SectionCard(title = "Источники") {
                    lesson.sources.forEach { src ->
                        Column(Modifier.fillMaxWidth().clickable {
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(src.url)))
                        }) {
                            Text(src.title, color = MaterialTheme.colorScheme.primary)
                            if (src.license.isNotBlank()) Text(src.license, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                    Text("Материал урока написан для приложения; ссылки ведут на оригинальную документацию.", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}

@Composable
private fun Step(n: Int, title: String, subtitle: String, done: Boolean, onClick: () -> Unit) {
    SectionCard(onClick = onClick) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(if (done) "✅" else "$n", style = MaterialTheme.typography.titleLarge, modifier = Modifier.width(40.dp))
            Column(Modifier.weight(1f)) {
                Text(title, style = MaterialTheme.typography.titleMedium)
                Text(subtitle, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@Composable
fun TheoryScreen(vm: AppViewModel, nav: NavHostController, lessonId: String) {
    val course by vm.course.collectAsState()
    val lesson = course?.lesson(lessonId) ?: return Loading()
    val scope = rememberCoroutineScope()
    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar(lesson.title, { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            RichText(lesson.theory)
            if (lesson.examples.isNotEmpty()) {
                HorizontalDivider()
                Text("Примеры кода", style = MaterialTheme.typography.titleLarge)
                lesson.examples.forEachIndexed { i, ex -> ExampleCard(i + 1, ex, vm) { code -> vm.editorSeed.value = code; nav.navigate(Routes.EDITOR) } }
            }
            Button(onClick = {
                scope.launch { vm.c.progress.markTheoryRead(lesson) }
                nav.navigate(Routes.practice(lessonId)) { popUpTo(Routes.theory(lessonId)) { inclusive = true } }
            }, modifier = Modifier.fillMaxWidth()) { Text("Прочитал(а) — к практике") }
            OutlinedButton(onClick = {
                scope.launch { vm.c.progress.markTheoryRead(lesson) }
                nav.navigate(Routes.note(lessonId))
            }, modifier = Modifier.fillMaxWidth()) { Text("Открыть конспект для тетради") }
        }
    }
}

@Composable
private fun ExampleCard(n: Int, ex: CodeExample, vm: AppViewModel, openInEditor: (String) -> Unit) {
    var run by androidx.compose.runtime.remember { mutableStateOf<RunResult?>(null) }
    var running by androidx.compose.runtime.remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    SectionCard(title = "Пример $n. ${ex.title}") {
        CodeBlock(ex.code)
        if (ex.lines.isNotEmpty()) {
            Text("Построчно:", style = MaterialTheme.typography.labelLarge)
            val codeLines = ex.code.lines().filter { it.isNotBlank() }
            ex.lines.forEachIndexed { i, expl ->
                Column {
                    codeLines.getOrNull(i)?.let { Text(it.trim(), style = MaterialTheme.typography.bodySmall.copy(fontFamily = com.pythonacademy.app.ui.theme.Mono), color = MaterialTheme.colorScheme.primary) }
                    Text("— $expl", style = MaterialTheme.typography.bodyMedium)
                }
            }
        }
        if (ex.output.isNotEmpty()) {
            Text("Результат:", style = MaterialTheme.typography.labelLarge)
            CodeBlock(ex.output, showLineNumbers = false, copyable = false)
        }
        if (ex.why.isNotBlank()) Text("Почему так: ${ex.why}", style = MaterialTheme.typography.bodyMedium)
        if (ex.stdin.isNotBlank()) Text("Ввод для примера: ${ex.stdin.replace("\n", " ⏎ ")}", style = MaterialTheme.typography.bodySmall)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            if (!ex.noRun) {
                Button(enabled = !running, onClick = {
                    running = true
                    scope.launch {
                        run = vm.c.runner.run(ex.code, ex.stdin)
                        running = false
                    }
                }) { Text(if (running) "Выполняется…" else "▶ Запустить") }
            } else {
                Text("Пример обращается к интернету — запустите его на компьютере.", style = MaterialTheme.typography.bodySmall, modifier = Modifier.weight(1f))
            }
            TextButton(onClick = { openInEditor(ex.code) }) { Text("В редактор") }
        }
        run?.let { OutputBlock(it.stdout, it.error, durationMs = it.durationMs) }
    }
}
