package com.pythonacademy.app.ui.screens

import android.app.Application
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.RadioButtonUnchecked
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.Icon
import androidx.compose.material3.ListItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import com.pythonacademy.app.ui.components.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavHostController
import com.pythonacademy.app.PythonAcademyApp
import com.pythonacademy.app.container
import com.pythonacademy.app.data.content.Difficulty
import com.pythonacademy.app.data.content.Lesson
import com.pythonacademy.app.data.content.PracticeTask
import com.pythonacademy.app.data.content.TaskKind
import com.pythonacademy.app.data.python.CheckResult
import com.pythonacademy.app.data.python.RunResult
import com.pythonacademy.app.domain.Answers
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.BackTopBar
import com.pythonacademy.app.ui.components.CodeBlock
import com.pythonacademy.app.ui.components.CodeEditor
import com.pythonacademy.app.ui.components.ErrorExplanation
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.OutputBlock
import com.pythonacademy.app.ui.components.Pill
import com.pythonacademy.app.ui.components.RichText
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.components.SymbolBar
import com.pythonacademy.app.ui.navigation.Routes
import com.pythonacademy.app.ui.theme.ErrorRed
import com.pythonacademy.app.ui.theme.Mono
import com.pythonacademy.app.ui.theme.Success
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch

@Composable
fun PracticeScreen(vm: AppViewModel, nav: NavHostController, lessonId: String) {
    val summary by vm.summary.collectAsState()
    val s = summary ?: return Loading()
    val lesson = s.course.lesson(lessonId) ?: return Loading()
    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Практика: ${lesson.title}", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            val solved = lesson.tasks.count { s.tasks[it.id]?.solved == true }
            Text("Решено $solved из ${lesson.tasks.size}", style = MaterialTheme.typography.titleMedium)
            Text("Задачи идут от лёгких к сложным. Подсказки открываются по одной, решение — после нескольких попыток.", style = MaterialTheme.typography.bodyMedium)
            lesson.tasks.forEachIndexed { i, t ->
                val tp = s.tasks[t.id]
                SectionCard(onClick = { nav.navigate(Routes.task(t.id)) }) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            if (tp?.solved == true) Icons.Default.CheckCircle else Icons.Default.RadioButtonUnchecked, null,
                            tint = if (tp?.solved == true) Success else MaterialTheme.colorScheme.outline,
                        )
                        Column(Modifier.weight(1f).padding(start = 12.dp)) {
                            Text("${i + 1}. ${t.title}", style = MaterialTheme.typography.titleSmall)
                            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                DifficultyPill(t.difficulty)
                                Pill(TaskKind.label(t.kind), MaterialTheme.colorScheme.surfaceVariant, MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                        if ((tp?.attempts ?: 0) > 0 && tp?.solved != true) Text("попыток: ${tp!!.attempts}", style = MaterialTheme.typography.labelSmall)
                    }
                }
            }
            Button(onClick = { nav.navigate(Routes.quiz(lessonId)) }, modifier = Modifier.fillMaxWidth()) { Text("Перейти к тесту") }
        }
    }
}

@Composable
fun DifficultyPill(d: String) {
    val (bg, fg) = when (d) {
        "easy" -> MaterialTheme.colorScheme.tertiaryContainer to MaterialTheme.colorScheme.onTertiaryContainer
        "medium" -> MaterialTheme.colorScheme.secondaryContainer to MaterialTheme.colorScheme.onSecondaryContainer
        else -> MaterialTheme.colorScheme.errorContainer to MaterialTheme.colorScheme.onErrorContainer
    }
    Pill(Difficulty.label(d), bg, fg)
}

class TaskViewModel(app: Application, val taskId: String) : AndroidViewModel(app) {
    private val c = app.container
    val task = MutableStateFlow<PracticeTask?>(null)
    val lesson = MutableStateFlow<Lesson?>(null)
    val code = MutableStateFlow(TextFieldValue(""))
    val stdin = MutableStateFlow("")
    val answer = MutableStateFlow("")
    val running = MutableStateFlow(false)
    val runResult = MutableStateFlow<RunResult?>(null)
    val check = MutableStateFlow<CheckResult?>(null)
    val predictVerdict = MutableStateFlow<Boolean?>(null)
    val attempts = MutableStateFlow(0)
    val solved = MutableStateFlow(false)
    val hints = MutableStateFlow(0)
    val solutionShown = MutableStateFlow(false)
    /** Код при открытии: если его не правили, черновик не сохраняем, чтобы не затереть вариант с другого устройства. */
    private var openedCode: String? = null

    init {
        viewModelScope.launch {
            val course = c.content.course()
            val t = course.task(taskId) ?: return@launch
            task.value = t
            lesson.value = course.lessonOfTask(taskId)
            val p = c.progress.taskProgress(taskId)
            code.value = TextFieldValue(p?.lastCode?.takeIf { it.isNotBlank() && !t.isPredict } ?: t.starter)
            openedCode = code.value.text
            attempts.value = p?.attempts ?: 0
            solved.value = p?.solved ?: false
            hints.value = p?.hintsShown ?: 0
            solutionShown.value = p?.solutionShown ?: false
            stdin.value = t.tests.firstOrNull { !it.hidden }?.stdin ?: ""
        }
    }

    val canSeeSolution get() = solved.value || attempts.value >= SOLUTION_AFTER

    fun run() {
        val t = task.value ?: return
        running.value = true
        viewModelScope.launch {
            runResult.value = c.runner.run(code.value.text, stdin.value)
            running.value = false
            c.progress.saveDraft(taskId, lesson.value!!.id, code.value.text)
        }
    }

    fun stop() = c.runner.stop()

    fun check(dailyTaskId: String?) {
        val t = task.value ?: return
        running.value = true
        viewModelScope.launch {
            val passed = if (t.isPredict) {
                val ok = Answers.matches(answer.value, t.answer ?: "")
                predictVerdict.value = ok
                ok
            } else {
                val r = c.runner.check(code.value.text, t.tests)
                check.value = r
                r.allPassed
            }
            c.progress.recordAttempt(taskId, if (t.isPredict) answer.value else code.value.text, passed, dailyTaskId)
            attempts.value += 1
            if (passed) solved.value = true
            running.value = false
        }
    }

    fun showHint() {
        val t = task.value ?: return
        if (hints.value < t.hints.size) {
            hints.value += 1
            viewModelScope.launch { c.progress.recordHint(taskId, lesson.value!!.id, hints.value) }
        }
    }

    fun showSolution() {
        solutionShown.value = true
        viewModelScope.launch { c.progress.recordSolutionShown(taskId, lesson.value!!.id) }
    }

    fun reset() {
        task.value?.let { code.value = TextFieldValue(it.starter) }
        check.value = null
        runResult.value = null
    }

    override fun onCleared() {
        val l = lesson.value ?: return
        val t = task.value ?: return
        if (t.isPredict) return
        val text = code.value.text
        if (text == openedCode) return
        val app = getApplication<PythonAcademyApp>()
        app.appScope.launch { app.container.progress.saveDraft(taskId, l.id, text) }
    }

    companion object {
        const val SOLUTION_AFTER = 3
    }
}

@Composable
fun TaskScreen(vm: AppViewModel, nav: NavHostController, taskId: String) {
    val app = androidx.compose.ui.platform.LocalContext.current.applicationContext as Application
    val tvm: TaskViewModel = viewModel(key = "task_$taskId") { TaskViewModel(app, taskId) }
    val task by tvm.task.collectAsState()
    val lesson by tvm.lesson.collectAsState()
    val t = task ?: return Loading()
    val code by tvm.code.collectAsState()
    val stdin by tvm.stdin.collectAsState()
    val answer by tvm.answer.collectAsState()
    val running by tvm.running.collectAsState()
    val runResult by tvm.runResult.collectAsState()
    val check by tvm.check.collectAsState()
    val verdict by tvm.predictVerdict.collectAsState()
    val attempts by tvm.attempts.collectAsState()
    val solved by tvm.solved.collectAsState()
    val hints by tvm.hints.collectAsState()
    val solutionShown by tvm.solutionShown.collectAsState()
    val daily by vm.daily.collectAsState()
    val settings by vm.settings.collectAsState()
    val isDaily = daily?.task?.id == taskId
    var confirmSolution by remember { mutableStateOf(false) }

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar(if (isDaily) "⭐ Задание дня" else (lesson?.title ?: "Задача"), { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                DifficultyPill(t.difficulty)
                Pill(TaskKind.label(t.kind), MaterialTheme.colorScheme.surfaceVariant, MaterialTheme.colorScheme.onSurfaceVariant)
                if (solved) Pill("✓ решено", Success, androidx.compose.ui.graphics.Color.White)
            }
            Text(t.title, style = MaterialTheme.typography.titleLarge)
            RichText(t.prompt)
            if (isDaily && daily?.taskSolved == true) Text("✅ Задание дня выполнено", color = Success)

            if (t.isPredict) {
                CodeBlock(t.starter)
                t.tests.firstOrNull()?.stdin?.takeIf { it.isNotBlank() }?.let {
                    Text("Пользователь вводит: ${it.replace("\n", " ⏎ ")}", style = MaterialTheme.typography.bodySmall)
                }
                OutlinedTextField(
                    value = answer, onValueChange = { tvm.answer.value = it },
                    label = { Text("Что выведет программа?") }, minLines = 2,
                    textStyle = TextStyle(fontFamily = Mono, fontSize = 14.sp), modifier = Modifier.fillMaxWidth(),
                )
                Button(onClick = { tvm.check(daily?.task?.id) }, enabled = !running && answer.isNotBlank(), modifier = Modifier.fillMaxWidth()) { Text("Проверить ответ") }
                verdict?.let { ok ->
                    SectionCard(container = if (ok) MaterialTheme.colorScheme.tertiaryContainer else MaterialTheme.colorScheme.errorContainer) {
                        Text(if (ok) "✅ Верно!" else "❌ Не совсем. Попробуйте ещё раз или запустите код ниже после решения.", fontWeight = FontWeight.Bold)
                        if (ok && t.explanation.isNotBlank()) Text(t.explanation)
                    }
                }
                if (solved || solutionShown) {
                    OutlinedButton(onClick = { tvm.run() }, enabled = !running) { Text("▶ Запустить этот код") }
                    runResult?.let { OutputBlock(it.stdout, it.error, running = running, durationMs = it.durationMs) }
                }
            } else {
                CodeEditor(code, { tvm.code.value = it }, fontSize = settings?.editorFontSize ?: 14, minLines = 8, errorLine = runResult?.error?.line)
                SymbolBar(code, { tvm.code.value = it })
                OutlinedTextField(
                    value = stdin, onValueChange = { tvm.stdin.value = it },
                    label = { Text("Ввод для запуска (каждая строка — отдельный input())") },
                    textStyle = TextStyle(fontFamily = Mono, fontSize = 13.sp), minLines = 1, modifier = Modifier.fillMaxWidth(),
                )
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (running) {
                        Button(onClick = { tvm.stop() }, colors = androidx.compose.material3.ButtonDefaults.buttonColors(containerColor = ErrorRed)) { Text("■ Стоп") }
                    } else {
                        OutlinedButton(onClick = { tvm.run() }) { Text("▶ Запустить") }
                        Button(onClick = { tvm.check(daily?.task?.id) }, modifier = Modifier.weight(1f)) { Text("Проверить решение") }
                    }
                }
                runResult?.let { OutputBlock(it.stdout, it.error, running = running, durationMs = it.durationMs) }
                check?.let { CheckResultCard(it, t) }
                TextButton(onClick = { tvm.reset() }) { Text("Сбросить код к началу") }
            }

            // Подсказки
            if (t.hints.isNotEmpty()) {
                SectionCard(title = "Подсказки ($hints из ${t.hints.size})") {
                    // Подсказка может содержать список шагов и блок кода (каркас решения).
                    t.hints.take(hints).forEachIndexed { i, h -> RichText("**${i + 1}.** $h") }
                    if (hints < t.hints.size) FilledTonalButton(onClick = { tvm.showHint() }) { Text("💡 Показать подсказку") }
                }
            }

            // Решение
            SectionCard(title = "Решение") {
                if (solutionShown || solved) {
                    if (solutionShown || solved) CodeBlock(t.solution)
                    if (t.explanation.isNotBlank()) Text(t.explanation, style = MaterialTheme.typography.bodyMedium)
                    if (!solutionShown && solved) Text("Сравните со своим вариантом: разные решения могут быть верными.", style = MaterialTheme.typography.bodySmall)
                } else if (attempts >= TaskViewModel.SOLUTION_AFTER) {
                    Text("Вы сделали $attempts попыток. Можно посмотреть решение — но сначала попробуйте последнюю подсказку.")
                    OutlinedButton(onClick = { confirmSolution = true }) { Text("Показать решение") }
                } else {
                    Text("Решение откроется после ${TaskViewModel.SOLUTION_AFTER} попыток проверки (сейчас: $attempts).", style = MaterialTheme.typography.bodyMedium)
                }
            }
            if (solved) {
                val next = lesson?.tasks?.let { list -> list.getOrNull(list.indexOfFirst { it.id == taskId } + 1) }
                if (next != null) Button(onClick = { nav.navigate(Routes.task(next.id)) { popUpTo(Routes.task(taskId)) { inclusive = true } } }, modifier = Modifier.fillMaxWidth()) { Text("Следующая задача") }
                else lesson?.let { l -> Button(onClick = { nav.navigate(Routes.quiz(l.id)) { popUpTo(Routes.task(taskId)) { inclusive = true } } }, modifier = Modifier.fillMaxWidth()) { Text("Все задачи урока — к тесту") } }
            }
        }
    }
    if (confirmSolution) {
        AlertDialog(
            onDismissRequest = { confirmSolution = false },
            title = { Text("Показать решение?") },
            text = { Text("Задача всё равно засчитается, когда вы сами напишете код и пройдёте проверку. Разберите решение и попробуйте повторить его без подсказки.") },
            confirmButton = { TextButton(onClick = { confirmSolution = false; tvm.showSolution() }) { Text("Показать") } },
            dismissButton = { TextButton(onClick = { confirmSolution = false }) { Text("Ещё попробую") } },
        )
    }
}

@Composable
private fun CheckResultCard(r: CheckResult, t: PracticeTask) {
    val ok = r.allPassed
    SectionCard(container = if (ok) MaterialTheme.colorScheme.tertiaryContainer else MaterialTheme.colorScheme.errorContainer) {
        Text(if (ok) "✅ Все проверки пройдены (${r.passed}/${r.total})" else "Пройдено ${r.passed} из ${r.total} проверок", fontWeight = FontWeight.Bold)
        r.results.forEach { tr ->
            Column(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                Text((if (tr.passed) "✓ " else "✗ ") + "Тест ${tr.index}" + if (tr.hidden) " (скрытый)" else "", fontWeight = FontWeight.SemiBold, color = if (tr.passed) Success else MaterialTheme.colorScheme.error)
                if (!tr.passed) {
                    if (tr.reason.isNotBlank()) Text(tr.reason, style = MaterialTheme.typography.bodyMedium)
                    if (!tr.hidden) {
                        if (tr.stdin.isNotBlank()) Text("Ввод: ${tr.stdin.replace("\n", " ⏎ ")}", style = MaterialTheme.typography.bodySmall, fontFamily = Mono)
                        tr.expected?.let { Text("Ожидалось:\n$it", style = MaterialTheme.typography.bodySmall, fontFamily = Mono) }
                        if (tr.expected != null) Text("Получено:\n${tr.got.ifEmpty { "(пусто)" }}", style = MaterialTheme.typography.bodySmall, fontFamily = Mono)
                    } else {
                        Text("Это скрытый тест: проверьте особые случаи (пустой ввод, ноль, отрицательные числа).", style = MaterialTheme.typography.bodySmall)
                    }
                    tr.error?.takeIf { !it.fromCheck }?.let { ErrorExplanation(it) }
                }
            }
        }
        if (ok && t.explanation.isNotBlank()) Text(t.explanation, style = MaterialTheme.typography.bodyMedium)
    }
}
