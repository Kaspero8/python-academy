package com.pythonacademy.app.ui.screens

import android.app.Application
import android.content.Intent
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.automirrored.filled.Redo
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.automirrored.filled.Undo
import androidx.compose.material.icons.filled.FileDownload
import androidx.compose.material.icons.filled.Keyboard
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Share
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilledTonalButton
import androidx.compose.ui.text.input.ImeAction
import com.pythonacademy.app.data.python.RunListener
import com.pythonacademy.app.ui.components.CodeSearch
import com.pythonacademy.app.ui.components.EditHistory
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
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
import com.pythonacademy.app.ui.components.Text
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
    /** Необязательный заранее подготовленный ввод; когда строки кончаются, input() спрашивает в консоли. */
    val stdin = MutableStateFlow("")
    val running = MutableStateFlow(false)
    val result = MutableStateFlow<RunResult?>(null)
    /** Вывод программы по мере появления (консоль). */
    val console = MutableStateFlow("")
    /** Подсказка input(), если программа сейчас ждёт строку; иначе null. */
    val waitingPrompt = MutableStateFlow<String?>(null)
    val programId = MutableStateFlow<Long?>(null)
    val title = MutableStateFlow("Новая программа")
    val programs = c.db.programs().observeAll()
    val history = EditHistory()
    val historyVersion = MutableStateFlow(0)

    fun edit(new: TextFieldValue) {
        history.record(code.value, new, System.currentTimeMillis())
        code.value = new
        historyVersion.value++
    }

    fun undo() { history.undo(code.value)?.let { code.value = it; historyVersion.value++ } }
    fun redo() { history.redo(code.value)?.let { code.value = it; historyVersion.value++ } }

    fun run() {
        running.value = true
        console.value = ""
        result.value = null
        waitingPrompt.value = null
        viewModelScope.launch {
            val listener = object : RunListener {
                override fun onOutput(text: String) { console.value += text }
                override fun onInputRequest(prompt: String) { waitingPrompt.value = prompt }
            }
            val r = c.runner.run(code.value.text, stdin.value, timeoutSec = 10.0, listener = listener)
            result.value = r
            console.value = r.stdout.ifEmpty { console.value }
            waitingPrompt.value = null
            running.value = false
        }
    }

    fun sendInput(line: String) {
        waitingPrompt.value = null
        c.runner.provideInput(line)
    }

    fun stop() {
        waitingPrompt.value = null
        c.runner.stop()
    }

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

    private fun load(id: Long?, newTitle: String, text: String, input: String) {
        programId.value = id
        title.value = newTitle
        code.value = TextFieldValue(text)
        stdin.value = input
        result.value = null
        console.value = ""
        history.reset()
        historyVersion.value++
    }

    fun open(p: SavedProgramEntity) = load(p.id, p.title, p.code, p.stdin)

    fun newProgram(seed: String = "") = load(null, "Новая программа", seed, "")

    fun delete(id: Long) {
        viewModelScope.launch {
            c.db.programs().delete(id)
            if (programId.value == id) newProgram()
        }
    }

    /** Имя файла для экспорта: название программы латиницей/кириллицей без спецсимволов. */
    fun fileName(): String {
        val base = title.value.replace(Regex("[^\\p{L}\\p{N}_-]+"), "_").trim('_').ifEmpty { "program" }
        return "$base.py"
    }

    fun exportTo(uri: Uri, onDone: (Boolean) -> Unit) {
        viewModelScope.launch(Dispatchers.IO) {
            val ok = runCatching {
                getApplication<Application>().contentResolver.openOutputStream(uri, "wt")!!.use { it.write(code.value.text.toByteArray(Charsets.UTF_8)) }
            }.isSuccess
            withContext(Dispatchers.Main) { onDone(ok) }
        }
    }
}

@Composable
fun EditorScreen(vm: AppViewModel) {
    val context = LocalContext.current
    val app = context.applicationContext as Application
    val evm: EditorViewModel = viewModel { EditorViewModel(app) }
    val code by evm.code.collectAsState()
    val stdin by evm.stdin.collectAsState()
    val running by evm.running.collectAsState()
    val result by evm.result.collectAsState()
    val console by evm.console.collectAsState()
    val waitingPrompt by evm.waitingPrompt.collectAsState()
    val title by evm.title.collectAsState()
    val programId by evm.programId.collectAsState()
    val programs by evm.programs.collectAsState(initial = emptyList())
    evm.historyVersion.collectAsState().value // перерисовка кнопок отмены/повтора
    val settings by vm.settings.collectAsState()
    val seed by vm.editorSeed.collectAsState()
    var saveDialog by remember { mutableStateOf(false) }
    var listDialog by remember { mutableStateOf(false) }
    var menu by remember { mutableStateOf(false) }
    var searchOpen by remember { mutableStateOf(false) }
    var query by remember { mutableStateOf("") }
    var showStdin by remember { mutableStateOf(false) }
    var inputLine by remember { mutableStateOf("") }
    var message by remember { mutableStateOf<String?>(null) }
    val exportLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/x-python")) { uri ->
        if (uri != null) evm.exportTo(uri) { ok -> message = if (ok) "Файл сохранён" else "Не удалось сохранить файл" }
    }

    LaunchedEffect(seed) {
        seed?.let { evm.newProgram(it); vm.editorSeed.value = null }
    }
    LaunchedEffect(waitingPrompt) { if (waitingPrompt != null) inputLine = "" }

    ScrollColumn {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("Редактор", style = MaterialTheme.typography.headlineSmall)
                Text(title + if (programId == null) " · не сохранена" else "", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            IconButton(onClick = { evm.undo() }, enabled = evm.history.canUndo) { Icon(Icons.AutoMirrored.Filled.Undo, "Отменить") }
            IconButton(onClick = { evm.redo() }, enabled = evm.history.canRedo) { Icon(Icons.AutoMirrored.Filled.Redo, "Повторить") }
            IconButton(onClick = { searchOpen = !searchOpen }) { Icon(Icons.Default.Search, "Поиск") }
            Box {
                IconButton(onClick = { menu = true }) { Icon(Icons.Default.MoreVert, "Ещё") }
                DropdownMenu(expanded = menu, onDismissRequest = { menu = false }) {
                    DropdownMenuItem(text = { Text("Новая программа") }, leadingIcon = { Icon(Icons.Default.Add, null) }, onClick = { menu = false; evm.newProgram() })
                    DropdownMenuItem(text = { Text("Мои программы") }, leadingIcon = { Icon(Icons.Default.FolderOpen, null) }, onClick = { menu = false; listDialog = true })
                    DropdownMenuItem(text = { Text("Сохранить") }, leadingIcon = { Icon(Icons.Default.Save, null) }, onClick = { menu = false; saveDialog = true })
                    DropdownMenuItem(text = { Text("Поделиться кодом") }, leadingIcon = { Icon(Icons.Default.Share, null) }, onClick = {
                        menu = false
                        val send = Intent(Intent.ACTION_SEND).apply {
                            type = "text/plain"
                            putExtra(Intent.EXTRA_SUBJECT, evm.fileName())
                            putExtra(Intent.EXTRA_TEXT, code.text)
                        }
                        context.startActivity(Intent.createChooser(send, "Поделиться кодом"))
                    })
                    DropdownMenuItem(text = { Text("Экспорт в .py") }, leadingIcon = { Icon(Icons.Default.FileDownload, null) }, onClick = { menu = false; exportLauncher.launch(evm.fileName()) })
                    DropdownMenuItem(
                        text = { Text(if (showStdin) "Скрыть заготовку ввода" else "Заготовка ввода") },
                        leadingIcon = { Icon(Icons.Default.Keyboard, null) },
                        onClick = { menu = false; showStdin = !showStdin },
                    )
                }
            }
        }
        if (searchOpen) {
            val count = remember(code.text, query) { CodeSearch.matches(code.text, query).size }
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(
                    query, { query = it }, singleLine = true, modifier = Modifier.weight(1f),
                    placeholder = { Text("Найти в коде") },
                    supportingText = { if (query.isNotEmpty()) Text(if (count == 0) "нет совпадений" else "совпадений: $count") },
                    keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                    keyboardActions = KeyboardActions(onSearch = { CodeSearch.next(code, query)?.let { evm.code.value = it } }),
                )
                FilledTonalButton(onClick = { CodeSearch.next(code, query)?.let { evm.code.value = it } }, enabled = count > 0) { Text("Далее") }
            }
        }
        CodeEditor(code, { evm.edit(it) }, fontSize = settings?.editorFontSize ?: 14, minLines = 12, errorLine = result?.error?.line)
        SymbolBar(code, { evm.edit(it) })
        if (showStdin) {
            OutlinedTextField(
                stdin, { evm.stdin.value = it },
                label = { Text("Заготовка ввода: строка на каждый input()") },
                supportingText = { Text("Когда строки закончатся, программа спросит в консоли.") },
                textStyle = TextStyle(fontFamily = Mono, fontSize = 13.sp), modifier = Modifier.fillMaxWidth(), minLines = 2,
            )
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            if (running) Button(onClick = { evm.stop() }, colors = ButtonDefaults.buttonColors(containerColor = ErrorRed), modifier = Modifier.weight(1f)) { Text("■ Остановить") }
            else Button(onClick = { evm.run() }, modifier = Modifier.weight(1f)) { Text("▶ Запустить") }
        }
        if (running || result != null) {
            OutputBlock(
                if (running) console else result?.stdout ?: "", result?.error, running = running, durationMs = result?.durationMs,
                inputSlot = if (waitingPrompt == null) null else { {
                    val send = { evm.sendInput(inputLine) }
                    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(top = 8.dp)) {
                        OutlinedTextField(
                            inputLine, { inputLine = it.replace("\n", "") }, singleLine = true, modifier = Modifier.weight(1f),
                            placeholder = { Text("Введите ответ и нажмите ↵") },
                            textStyle = TextStyle(fontFamily = Mono, fontSize = 14.sp),
                            keyboardOptions = KeyboardOptions(imeAction = ImeAction.Send),
                            keyboardActions = KeyboardActions(onSend = { send() }),
                        )
                        IconButton(onClick = send) { Icon(Icons.AutoMirrored.Filled.Send, "Отправить") }
                    }
                } },
            )
        }
        message?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.primary) }
        Text(
            "Код выполняется настоящим Python 3.13 прямо на телефоне, без интернета, в отдельном защищённом процессе. " +
                "Если программа спрашивает input(), ответ вводится прямо в консоли. Лимит времени — 10 секунд (ожидание ввода не считается).",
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
