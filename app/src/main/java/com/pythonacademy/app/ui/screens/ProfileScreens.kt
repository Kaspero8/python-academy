package com.pythonacademy.app.ui.screens

import android.Manifest
import android.app.TimePickerDialog
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.IntentSenderRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.selectable
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.MenuBook
import androidx.compose.material.icons.filled.BarChart
import androidx.compose.material.icons.filled.EmojiEvents
import androidx.compose.material.icons.filled.LocalFireDepartment
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.ListItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
import com.pythonacademy.app.ui.components.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.navigation.NavHostController
import com.pythonacademy.app.BuildConfig
import com.pythonacademy.app.PythonAcademyApp
import com.pythonacademy.app.data.settings.SettingsLabels
import com.pythonacademy.app.data.settings.UserSettings
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.BackTopBar
import com.pythonacademy.app.ui.components.Loading
import com.pythonacademy.app.ui.components.ScrollColumn
import com.pythonacademy.app.ui.components.SectionCard
import com.pythonacademy.app.ui.navigation.Routes
import com.pythonacademy.app.widget.WidgetUpdater
import com.pythonacademy.app.work.Notifications
import kotlinx.coroutines.launch
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

@Composable
fun ProfileScreen(vm: AppViewModel, nav: NavHostController) {
    val summary by vm.summary.collectAsState()
    val settings by vm.settings.collectAsState()
    val s = summary ?: return Loading()
    val set = settings ?: return Loading()
    val plan = remember(set, s.course) { PlanBuilder.build(set, s.course) }
    ScrollColumn {
        Text(if (set.name.isBlank()) "Профиль" else set.name, style = MaterialTheme.typography.headlineSmall)
        SectionCard(container = MaterialTheme.colorScheme.primaryContainer) {
            Text("⭐ ${s.xpLevel.title} • уровень ${s.xpLevel.level}", style = MaterialTheme.typography.titleMedium)
            Text("${s.totalXp} XP • курс пройден на ${s.percent}% • серия 🔥 ${s.streak.current}")
        }
        SectionCard(title = "Мой план") {
            Text(plan.dailyGoal)
            Text("Опыт: ${SettingsLabels.of(SettingsLabels.experience, set.experience)}", style = MaterialTheme.typography.bodyMedium)
            Text("Цель: ${SettingsLabels.of(SettingsLabels.goals, set.goal)}", style = MaterialTheme.typography.bodyMedium)
            Text(plan.focus, style = MaterialTheme.typography.bodyMedium)
            Text("Весь курс примерно за ${plan.weeksTotal} нед. при таком темпе.", style = MaterialTheme.typography.bodySmall)
        }
        NavRow(Icons.Default.LocalFireDepartment, "Серия и календарь", "Рекорд ${s.streak.longest}, заморозок ${s.freezes}") { nav.navigate(Routes.STREAK) }
        NavRow(Icons.Default.BarChart, "Статистика", "Время, активность, история тестов") { nav.navigate(Routes.STATS) }
        NavRow(Icons.Default.EmojiEvents, "Достижения", "XP и награды") { nav.navigate(Routes.ACHIEVEMENTS) }
        NavRow(Icons.AutoMirrored.Filled.MenuBook, "Материалы и источники", "Официальная документация Python") { nav.navigate(Routes.RESOURCES) }
        NavRow(Icons.Default.Settings, "Настройки", "План, тема, синхронизация, резервная копия") { nav.navigate(Routes.SETTINGS) }
    }
}

@Composable
private fun NavRow(icon: ImageVector, title: String, subtitle: String, onClick: () -> Unit) {
    SectionCard(onClick = onClick) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(icon, null, tint = MaterialTheme.colorScheme.primary)
            Column(Modifier.padding(start = 16.dp)) {
                Text(title, style = MaterialTheme.typography.titleSmall)
                Text(subtitle, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@Composable
fun SettingsScreen(vm: AppViewModel, nav: NavHostController) {
    val settings by vm.settings.collectAsState()
    val set = settings ?: return Loading()
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var picker by remember { mutableStateOf<String?>(null) }
    var nameDialog by remember { mutableStateOf(false) }
    val notifPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (!granted) Toast.makeText(context, "Без разрешения напоминания не будут показываться", Toast.LENGTH_LONG).show()
    }
    fun save(s: UserSettings) = vm.saveSettings(s)

    val exportLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        if (uri != null) scope.launch {
            val msg = runCatching { vm.c.backup.export(uri, vm.c.clock.nowMs()) }.fold({ "Резервная копия сохранена" }, { "Ошибка: ${it.message}" })
            Toast.makeText(context, msg, Toast.LENGTH_LONG).show()
        }
    }
    var importUri by remember { mutableStateOf<Uri?>(null) }
    val importLauncher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> importUri = uri }

    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Настройки", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            SectionCard(title = "Персональный план") {
                SettingRow("Имя", set.name.ifBlank { "не указано" }) { nameDialog = true }
                SettingRow("Опыт", SettingsLabels.of(SettingsLabels.experience, set.experience)) { picker = "experience" }
                SettingRow("Минут в день", "${set.minutesPerDay} мин") { picker = "minutes" }
                SettingRow("Цель", SettingsLabels.of(SettingsLabels.goals, set.goal)) { picker = "goal" }
                SettingRow("Интерес", SettingsLabels.of(SettingsLabels.interests, set.interest)) { picker = "interest" }
            }
            SectionCard(title = "Оформление") {
                SettingRow("Тема", when (set.theme) { "light" -> "Светлая"; "dark" -> "Тёмная"; else -> "Как в системе" }) { picker = "theme" }
                Text("Размер шрифта в редакторе: ${set.editorFontSize}", style = MaterialTheme.typography.bodyMedium)
                Slider(value = set.editorFontSize.toFloat(), onValueChange = { save(set.copy(editorFontSize = it.toInt())) }, valueRange = 11f..20f, steps = 8)
            }
            SectionCard(title = "Напоминания") {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Ежедневное напоминание", modifier = Modifier.weight(1f))
                    Switch(checked = set.reminderEnabled, onCheckedChange = {
                        save(set.copy(reminderEnabled = it))
                        if (it && Build.VERSION.SDK_INT >= 33 && !Notifications.canNotify(context)) notifPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
                    })
                }
                SettingRow("Время", "%02d:%02d".format(set.reminderHour, set.reminderMinute)) {
                    TimePickerDialog(context, { _, h, m -> save(set.copy(reminderHour = h, reminderMinute = m)) }, set.reminderHour, set.reminderMinute, true).show()
                }
                Text("Напоминание приходит, только если сегодня вы ещё не занимались.", style = MaterialTheme.typography.bodySmall)
            }
            SectionCard(title = "Материалы") {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Обновлять список материалов раз в неделю (по Wi-Fi или мобильной сети)", modifier = Modifier.weight(1f))
                    Switch(checked = set.autoSync, onCheckedChange = { save(set.copy(autoSync = it)) })
                }
            }
            CloudSyncCard(vm)
            SectionCard(title = "Резервная копия") {
                Text("Сохраните прогресс, серию, конспекты и программы в файл — например, перед сменой телефона.", style = MaterialTheme.typography.bodyMedium)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = {
                        val date = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())
                        exportLauncher.launch("python-academy-$date.json")
                    }) { Text("Сохранить в файл") }
                    OutlinedButton(onClick = { importLauncher.launch(arrayOf("application/json", "text/plain", "application/octet-stream")) }) { Text("Восстановить") }
                }
            }
            SectionCard(title = "О приложении") {
                Text("Python Academy ${BuildConfig.VERSION_NAME}", style = MaterialTheme.typography.titleSmall)
                Text("Python выполняется на устройстве с помощью Chaquopy (лицензия MIT) и CPython 3.13 (лицензия PSF).", style = MaterialTheme.typography.bodySmall)
                Text("Учебные материалы написаны для этого приложения. Ссылки на документацию ведут на docs.python.org (© Python Software Foundation).", style = MaterialTheme.typography.bodySmall)
                Text("Приложение не собирает личные данные и не использует API-ключи. Интернет нужен для обновления материалов, учебных проектов с API и синхронизации, если вы вошли через Google: тогда прогресс хранится на вашем Google Диске.", style = MaterialTheme.typography.bodySmall)
            }
        }
    }

    importUri?.let { uri ->
        AlertDialog(
            onDismissRequest = { importUri = null },
            title = { Text("Восстановить из копии?") },
            text = { Text("Текущий прогресс на этом телефоне будет заменён данными из файла.") },
            confirmButton = {
                TextButton(onClick = {
                    importUri = null
                    scope.launch {
                        val msg = runCatching { vm.c.backup.import(uri) }.fold({ "Прогресс восстановлен" }, { "Ошибка: ${it.message}" })
                        vm.refreshDay()
                        WidgetUpdater.updateAll(context)
                        Toast.makeText(context, msg, Toast.LENGTH_LONG).show()
                    }
                }) { Text("Восстановить") }
            },
            dismissButton = { TextButton(onClick = { importUri = null }) { Text("Отмена") } },
        )
    }

    if (nameDialog) {
        var name by remember { mutableStateOf(set.name) }
        AlertDialog(
            onDismissRequest = { nameDialog = false },
            title = { Text("Как к вам обращаться") },
            text = { OutlinedTextField(name, { name = it.take(30) }, singleLine = true) },
            confirmButton = { TextButton(onClick = { save(set.copy(name = name.trim())); nameDialog = false }) { Text("Сохранить") } },
            dismissButton = { TextButton(onClick = { nameDialog = false }) { Text("Отмена") } },
        )
    }

    picker?.let { key ->
        val (title, options, current) = when (key) {
            "experience" -> Triple("Опыт", SettingsLabels.experience, set.experience)
            "minutes" -> Triple("Минут в день", SettingsLabels.minutes.map { it.toString() to "$it минут" }, set.minutesPerDay.toString())
            "goal" -> Triple("Цель", SettingsLabels.goals, set.goal)
            "interest" -> Triple("Интерес", SettingsLabels.interests, set.interest)
            else -> Triple("Тема", listOf("system" to "Как в системе", "light" to "Светлая", "dark" to "Тёмная"), set.theme)
        }
        AlertDialog(
            onDismissRequest = { picker = null },
            title = { Text(title) },
            text = {
                Column {
                    options.forEach { (k, label) ->
                        Row(
                            Modifier.fillMaxWidth().selectable(selected = k == current, role = Role.RadioButton, onClick = {
                                save(
                                    when (key) {
                                        "experience" -> set.copy(experience = k)
                                        "minutes" -> set.copy(minutesPerDay = k.toInt())
                                        "goal" -> set.copy(goal = k)
                                        "interest" -> set.copy(interest = k)
                                        else -> set.copy(theme = k)
                                    },
                                )
                                picker = null
                            }).padding(vertical = 8.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            RadioButton(selected = k == current, onClick = null)
                            Text(label, modifier = Modifier.padding(start = 8.dp))
                        }
                    }
                }
            },
            confirmButton = { TextButton(onClick = { picker = null }) { Text("Закрыть") } },
        )
    }
}

@Composable
private fun SettingRow(label: String, value: String, onClick: () -> Unit) {
    ListItem(
        headlineContent = { Text(label) },
        supportingContent = { Text(value) },
        modifier = Modifier.clickable(onClick = onClick),
    )
}

/** Вход через Google и общий прогресс на телефоне и компьютере. */
@Composable
private fun CloudSyncCard(vm: AppViewModel) {
    val cloud = vm.c.cloud
    val s by cloud.state.collectAsState()
    val context = LocalContext.current
    val appScope = (context.applicationContext as PythonAcademyApp).appScope
    var login by remember { mutableStateOf(false) }
    val google = rememberLauncherForActivityResult(ActivityResultContracts.StartIntentSenderForResult()) { result ->
        appScope.launch {
            cloud.finishSignIn(result.data)
            login = false
        }
    }
    val signIn: () -> Unit = {
        login = true
        appScope.launch {
            val window = cloud.signIn()
            if (window != null) google.launch(IntentSenderRequest.Builder(window.intentSender).build()) else login = false
        }
    }
    SectionCard(title = "Синхронизация между устройствами") {
        if (s.email != null) {
            Text("Вы вошли как ${s.email}. Войдите в этот же аккаунт на компьютере, и прогресс будет общим.", style = MaterialTheme.typography.bodyMedium)
            Text(
                when {
                    s.busy -> "Синхронизируем…"
                    s.lastAt > 0 -> "Синхронизировано в ${SimpleDateFormat("HH:mm", Locale.US).format(Date(s.lastAt))}."
                    else -> "Ещё не синхронизировано после запуска."
                },
                style = MaterialTheme.typography.bodySmall,
            )
        } else {
            Text(
                "Войдите через Google, и уроки, задачи, серия и программы будут одинаковыми на телефоне и компьютере. Прогресс хранится в скрытой папке приложения на вашем Google Диске, другие ваши файлы приложению не видны.",
                style = MaterialTheme.typography.bodyMedium,
            )
        }
        s.error?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error) }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            if (s.email == null || s.needLogin) {
                Button(enabled = !login, onClick = signIn) { Text("Войти через Google") }
            } else {
                Button(enabled = !s.busy, onClick = { appScope.launch { cloud.sync() } }) { Text("Синхронизировать") }
            }
            if (s.email != null) OutlinedButton(onClick = { appScope.launch { cloud.signOut() } }) { Text("Выйти") }
        }
    }
}

@Composable
fun ResourcesScreen(vm: AppViewModel, nav: NavHostController) {
    val context = LocalContext.current
    val items by vm.c.sync.observe().collectAsState(initial = emptyList())
    val last by vm.c.sync.observeLastSync().collectAsState(initial = null)
    val latest by vm.c.sync.observeLatestPython().collectAsState(initial = null)
    val pending by vm.c.sync.observeCoursePending().collectAsState(initial = null)
    val scope = rememberCoroutineScope()
    var syncing by remember { mutableStateOf(false) }
    var report by remember { mutableStateOf<String?>(null) }
    val fmt = remember { SimpleDateFormat("d MMMM yyyy, HH:mm", Locale("ru")) }
    Scaffold(contentWindowInsets = androidx.compose.foundation.layout.WindowInsets(0, 0, 0, 0), topBar = { BackTopBar("Материалы", { nav.popBackStack() }) }) { pad ->
        ScrollColumn(Modifier.padding(pad)) {
            Text("Курс полностью встроен в приложение и работает без интернета. Здесь — ссылки на официальную документацию Python и других открытых источников. Каждая ссылка открывает оригинал.", style = MaterialTheme.typography.bodyMedium)
            SectionCard {
                Text("Последнее обновление: " + (last?.toLongOrNull()?.let { fmt.format(Date(it)) } ?: "ещё не было"), style = MaterialTheme.typography.bodyMedium)
                latest?.let { Text("Актуальная версия Python: $it (по данным endoflife.date)", style = MaterialTheme.typography.bodyMedium) }
                Text(
                    "Версия курса: ${vm.c.content.loadedVersion}" + if (vm.c.content.fromUpdate) " (обновлена из интернета)" else " (встроенная)",
                    style = MaterialTheme.typography.bodyMedium,
                )
                val pendingVersion = pending?.toIntOrNull()
                if (pendingVersion != null && pendingVersion > vm.c.content.loadedVersion) {
                    Text("✨ Загружена версия курса $pendingVersion. Она включится при следующем запуске приложения.", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.primary)
                }
                Button(enabled = !syncing, onClick = {
                    syncing = true
                    scope.launch {
                        val r = vm.c.sync.sync(vm.c.clock.nowMs())
                        report = buildString {
                            append(if (r.added > 0) "Получено разделов: ${r.added}." else "Новых данных не получено.")
                            r.course?.let { cu ->
                                when {
                                    cu.downloaded -> append("\nЗагружена новая версия курса ${cu.remoteVersion}: она включится после перезапуска.")
                                    cu.remoteVersion != null -> append("\nКурс актуален (версия ${cu.installedVersion}).")
                                }
                            }
                            if (r.errors.isNotEmpty()) append("\nНе удалось связаться: ").append(r.errors.joinToString("; "))
                            if (r.errors.isNotEmpty()) append("\nСохранённые материалы по-прежнему доступны.")
                        }
                        syncing = false
                    }
                }) { Text(if (syncing) "Обновление…" else "Обновить сейчас") }
                report?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
            }
            items.groupBy { it.section }.forEach { (section, list) ->
                SectionCard(title = section) {
                    list.forEach { r ->
                        Column(Modifier.fillMaxWidth().clickable { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(r.url))) }.padding(vertical = 4.dp)) {
                            Text(r.title, color = MaterialTheme.colorScheme.primary)
                            Text(r.url.removePrefix("https://"), style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                    Text(list.first().license, style = MaterialTheme.typography.labelSmall)
                }
            }
        }
    }
}
