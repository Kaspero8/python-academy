package com.pythonacademy.app.ui.screens

import android.app.Application
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.FolderOpen
import androidx.compose.material.icons.filled.Save
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ListItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import com.pythonacademy.app.container
import com.pythonacademy.app.data.db.SavedProgramEntity
import com.pythonacademy.app.data.python.RunResult
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.CodeEditor
import com.pythonacademy.app.ui.components.OutputBlock
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SymbolBar
import com.pythonacademy.app.ui.theme.ErrorRed
import com.pythonacademy.app.ui.theme.Mono
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private const val DEFAULT_CODE = "# Пишите здесь свой код на Python и нажмите «Запустить»\nname = input(\"Как вас зовут? \")\nprint(\"Привет,\", name + \"!\")\n"

class EditorViewModel(app: Application) : AndroidViewModel(app) {
    private val c = app.container
    val code = MutableStateFlow(TextFieldValue(DEFAULT_CODE))
    val stdin = MutableStateFlow("Аня")
    val running = MutableStateFlow(false)
    val result = MutableStateFlow<RunResult?>(null)
    val programId = MutableStateFlow<Long?>(null)
    val title = MutableStateFlow("Новая программа")
    val programs = c.db.programs().observeAll()

    fun run() {
        running.value = true
        viewModelScope.launch {
            result.value = c.runner.run(code.value.text, stdin.value, timeoutSec = 10.0)
            running.value = false
        }
    }

    fun stop() = c.runner.stop()

    fun save(newTitle: String) {
        viewModelScope.launch {
            val now = c.clock.nowMs()
            val id = programId.value
            if (id == null) {
                programId.value = c.db.programs().insert(SavedProgramEntity(title = newTitle, code = code.value.text, stdin = stdin.value, createdAt = now, updatedAt = now))
            } else {
                val old = c.db.programs().get(id)
                c.db.programs().upsert(SavedProgramEntity(id, newTitle, code.value.text, stdin.value, old?.createdAt ?: now, now))
            }
            title.value = newTitle
            c.progress.onProgramSaved()
        }
    }

    fun open(p: SavedProgramEntity) {
        programId.value = p.id
        title.value = p.title
        code.value = TextFieldValue(p.code)
        stdin.value = p.stdin
        result.value = null
    }

    fun newProgram(seed: String = "") {
        programId.value = null
        title.value = "Новая программа"
        code.value = TextFieldValue(seed)
        stdin.value = ""
        result.value = null
    }

    fun delete(id: Long) {
        viewModelScope.launch {
            c.db.programs().delete(id)
            if (programId.value == id) newProgram()
        }
    }
}

@Composable
fun EditorScreen(vm: AppViewModel) {
    val app = LocalContext.current.applicationContext as Application
    val evm: EditorViewModel = viewModel { EditorViewModel(app) }
    val code by evm.code.collectAsState()
    val stdin by evm.stdin.collectAsState()
    val running by evm.running.collectAsState()
    val result by evm.result.collectAsState()
    val title by evm.title.collectAsState()
    val programId by evm.programId.collectAsState()
    val programs by evm.programs.collectAsState(initial = emptyList())
    val settings by vm.settings.collectAsState()
    val seed by vm.editorSeed.collectAsState()
    var saveDialog by remember { mutableStateOf(false) }
    var listDialog by remember { mutableStateOf(false) }

    LaunchedEffect(seed) {
        seed?.let { evm.newProgram(it); vm.editorSeed.value = null }
    }

    ScrollColumn {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("Редактор Python", style = MaterialTheme.typography.headlineSmall)
                Text(title + if (programId == null) " (не сохранена)" else "", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            IconButton(onClick = { evm.newProgram() }) { Icon(Icons.Default.Add, "Новая программа") }
            IconButton(onClick = { listDialog = true }) { Icon(Icons.Default.FolderOpen, "Мои программы") }
            IconButton(onClick = { saveDialog = true }) { Icon(Icons.Default.Save, "Сохранить") }
        }
        CodeEditor(code, { evm.code.value = it }, fontSize = settings?.editorFontSize ?: 14, minLines = 12, errorLine = result?.error?.line)
        SymbolBar(code, { evm.code.value = it })
        OutlinedTextField(
            stdin, { evm.stdin.value = it },
            label = { Text("Ввод (stdin): каждая строка — ответ на один input()") },
            textStyle = TextStyle(fontFamily = Mono, fontSize = 13.sp), modifier = Modifier.fillMaxWidth(), minLines = 2,
        )
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            if (running) Button(onClick = { evm.stop() }, colors = ButtonDefaults.buttonColors(containerColor = ErrorRed), modifier = Modifier.weight(1f)) { Text("■ Остановить") }
            else Button(onClick = { evm.run() }, modifier = Modifier.weight(1f)) { Text("▶ Запустить") }
        }
        if (running || result != null) OutputBlock(result?.stdout ?: "", result?.error, running = running, durationMs = result?.durationMs)
        Text(
            "Код выполняется настоящим Python 3.13 прямо на телефоне, без интернета. Программы работают с файлами только внутри папки приложения; лимит времени — 10 секунд.",
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }

    if (saveDialog) {
        var name by remember { mutableStateOf(if (title == "Новая программа") "" else title) }
        AlertDialog(
            onDismissRequest = { saveDialog = false },
            title = { Text("Сохранить программу") },
            text = { OutlinedTextField(name, { name = it.take(60) }, label = { Text("Название") }, singleLine = true) },
            confirmButton = { TextButton(enabled = name.isNotBlank(), onClick = { evm.save(name.trim()); saveDialog = false }) { Text("Сохранить") } },
            dismissButton = { TextButton(onClick = { saveDialog = false }) { Text("Отмена") } },
        )
    }
    if (listDialog) {
        val fmt = remember { SimpleDateFormat("d MMM, HH:mm", Locale("ru")) }
        AlertDialog(
            onDismissRequest = { listDialog = false },
            title = { Text("Мои программы") },
            text = {
                if (programs.isEmpty()) Text("Сохранённых программ пока нет. Напишите код и нажмите значок дискеты.")
                else LazyColumn(Modifier.heightIn(max = 400.dp)) {
                    items(programs, key = { it.id }) { p ->
                        ListItem(
                            headlineContent = { Text(p.title) },
                            supportingContent = { Text("изменена ${fmt.format(Date(p.updatedAt))}") },
                            trailingContent = { IconButton(onClick = { evm.delete(p.id) }) { Icon(Icons.Default.Delete, "Удалить") } },
                            modifier = Modifier.fillMaxWidth().clickable { evm.open(p); listDialog = false },
                        )
                    }
                }
            },
            confirmButton = { TextButton(onClick = { listDialog = false }) { Text("Закрыть") } },
        )
    }
}
