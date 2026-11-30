package com.pythonacademy.app.ui.screens

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import com.pythonacademy.app.ui.components.Text
import com.pythonacademy.app.ui.components.NotePrinter
import androidx.compose.material.icons.filled.Print
import androidx.compose.material3.IconButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.navigation.NavHostController
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.BackTopBar
import com.pythonacademy.app.ui.components.CodeBlock
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.Pill
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.components.inline
import com.pythonacademy.app.ui.navigation.Routes
import com.pythonacademy.app.ui.theme.Success
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private val statusFilters = listOf(-1 to "Все", 0 to "Не переписаны", 1 to "Переписываю", 2 to "Переписаны")

@Composable
fun NotesScreen(vm: AppViewModel, nav: NavHostController) {
    val summary by vm.summary.collectAsState()
    val s = summary ?: return Loading()
    var level by rememberSaveable { mutableIntStateOf(0) }
    var status by rememberSaveable { mutableIntStateOf(-1) }
    var query by rememberSaveable { mutableStateOf("") }
    val lessons = s.course.lessons.filter { l ->
        val st = s.notes[l.id]?.status ?: 0
        (level == 0 || l.levelId == level) &&
            (status == -1 || st == status) &&
            (query.isBlank() || l.title.contains(query, true) || l.note.title.contains(query, true) || l.note.definition.contains(query, true))
    }
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item {
            Text("Конспекты для тетради", style = MaterialTheme.typography.headlineSmall)
            Text(
                "Переписано ${s.notesRewritten} из ${s.course.lessons.size}. Переписывание от руки помогает запомнить синтаксис — каждый конспект занимает 5–10 минут.",
                style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        item {
            OutlinedTextField(query, { query = it }, leadingIcon = { Icon(Icons.Default.Search, null) }, placeholder = { Text("Поиск по темам") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        }
        item {
            Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                FilterChip(level == 0, { level = 0 }, { Text("Все уровни") })
                s.course.levels.forEach { lv -> FilterChip(level == lv.id, { level = lv.id }, { Text("Ур. ${lv.id}") }) }
            }
            Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                statusFilters.forEach { (k, label) -> FilterChip(status == k, { status = k }, { Text(label) }) }
            }
        }
        if (lessons.isEmpty()) item { Text("Ничего не найдено по этим фильтрам.") }
        items(lessons, key = { it.id }) { l ->
            val st = s.notes[l.id]?.status ?: 0
            SectionCard(onClick = { nav.navigate(Routes.note(l.id)) }) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Уровень ${l.levelId} • ${l.title}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                        Text(l.note.title, style = MaterialTheme.typography.titleSmall)
                    }
                    when (st) {
                        2 -> Pill("✓ переписан", Success, androidx.compose.ui.graphics.Color.White)
                        1 -> Pill("в процессе", MaterialTheme.colorScheme.secondaryContainer, MaterialTheme.colorScheme.onSecondaryContainer)
                        else -> Pill("не переписан", MaterialTheme.colorScheme.surfaceVariant, MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
        }
    }
}

@Composable
fun NoteScreen(vm: AppViewModel, nav: NavHostController, lessonId: String) {
    val summary by vm.summary.collectAsState()
    val s = summary ?: return Loading()
    val lesson = s.course.lesson(lessonId) ?: return Loading()
    val n = lesson.note
    val progress = s.notes[lessonId]
    val status = progress?.status ?: 0
    val scope = rememberCoroutineScope()
    val fmt = SimpleDateFormat("d MMMM yyyy, HH:mm", Locale("ru"))
    val context = androidx.compose.ui.platform.LocalContext.current
    var elapsed by rememberSaveable { mutableLongStateOf(0L) }
    LaunchedEffect(status) {
        while (status == 1) {
            val start = progress?.startedAt ?: System.currentTimeMillis()
            elapsed = (System.currentTimeMillis() - start) / 1000
            delay(1000)
        }
    }

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = {
        BackTopBar("Конспект", { nav.popBackStack() }) {
            IconButton(onClick = { NotePrinter.print(context, lesson) }) { Icon(Icons.Default.Print, "Печать или PDF") }
        }
    }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            Text("Уровень ${lesson.levelId} • урок «${lesson.title}»", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
            // Конспект оформлен как страница тетради: заголовок, определение, правила, синтаксис, код, вывод, замечания.
            SectionCard(container = MaterialTheme.colorScheme.surfaceContainerLow) {
                Text(n.title, style = MaterialTheme.typography.headlineSmall)
                NotePart("Определение") { Text(inline(n.definition), style = MaterialTheme.typography.bodyLarge) }
                if (n.rules.isNotEmpty()) NotePart("Правила") {
                    n.rules.forEachIndexed { i, r -> Text(inline("${i + 1}. $r"), style = MaterialTheme.typography.bodyLarge) }
                }
                if (n.syntax.isNotBlank()) NotePart("Синтаксис") { CodeBlock(n.syntax, showLineNumbers = false) }
                if (n.code.isNotBlank()) NotePart("Пример кода") { CodeBlock(n.code) }
                if (n.output.isNotBlank()) NotePart("Результат") { CodeBlock(n.output, showLineNumbers = false, copyable = false) }
                if (n.stdin.isNotBlank()) Text("(ввод: ${n.stdin.replace("\n", " ⏎ ")})", style = MaterialTheme.typography.bodySmall)
                if (n.remarks.isNotEmpty()) NotePart("Важно запомнить") {
                    n.remarks.forEach { Text(inline("• $it"), style = MaterialTheme.typography.bodyLarge) }
                }
            }
            when (status) {
                0 -> Button(onClick = { scope.launch { vm.c.progress.startNote(lesson) } }, modifier = Modifier.fillMaxWidth()) { Text("✍️ Начать переписывать") }
                1 -> {
                    Text("Переписываете уже ${elapsed / 60} мин ${elapsed % 60} с. Пишите от руки: заголовок, определение, правила, код и вывод.", style = MaterialTheme.typography.bodyMedium)
                    Button(onClick = { scope.launch { vm.c.progress.markNoteRewritten(lesson) } }, modifier = Modifier.fillMaxWidth()) { Text("✓ Отметить как переписанный") }
                }
                else -> {
                    Text("✅ Переписан" + (progress?.rewrittenAt?.let { " ${fmt.format(Date(it))}" } ?: ""), color = Success, fontWeight = FontWeight.SemiBold)
                    OutlinedButton(onClick = { scope.launch { vm.c.progress.reopenNote(lesson) } }, modifier = Modifier.fillMaxWidth()) { Text("Открыть заново и переписать ещё раз") }
                }
            }
            val nextNote = s.course.lessons.firstOrNull { (s.notes[it.id]?.status ?: 0) != 2 && it.id != lessonId }
            if (status == 2 && nextNote != null) {
                OutlinedButton(onClick = { nav.navigate(Routes.note(nextNote.id)) { popUpTo(Routes.note(lessonId)) { inclusive = true } } }, modifier = Modifier.fillMaxWidth()) {
                    Text("Следующий непереписанный: ${nextNote.note.title}")
                }
            }
        }
    }
}

@Composable
private fun NotePart(title: String, content: @Composable () -> Unit) {
    Column(Modifier.fillMaxWidth().padding(top = 6.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(title.uppercase(), style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
        content()
    }
}
