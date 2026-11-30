package com.pythonacademy.app.ui.screens

import android.Manifest
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import com.pythonacademy.app.ui.components.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.pythonacademy.app.data.content.Course
import com.pythonacademy.app.data.settings.SettingsLabels
import com.pythonacademy.app.data.settings.UserSettings
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.components.SectionCard

/** Персональный план на основе ответов. */
data class StudyPlan(
    val lessonsPerWeek: Double,
    val weeksTotal: Int,
    val startHint: String,
    val focus: String,
    val dailyGoal: String,
)

object PlanBuilder {
    fun build(s: UserSettings, course: Course?): StudyPlan {
        val totalMinutes = course?.lessons?.sumOf { it.minutes + 20 } ?: 65 * 35
        val perDay = s.minutesPerDay
        val days = (totalMinutes / perDay.toDouble())
        val weeks = kotlin.math.ceil(days / 6.0).toInt().coerceAtLeast(1)
        val avgLesson = (course?.lessons?.map { it.minutes + 20 }?.average() ?: 35.0)
        val lessonsPerWeek = perDay * 6 / avgLesson
        val start = when (s.experience) {
            "none" -> "Начните с первого урока — объясняем всё с нуля."
            "little" -> "Пройдите уровень 1 в быстром темпе: тесты помогут понять, что уже знаете."
            else -> "Можно быстро пройти тесты уровней 1–2 и сосредоточиться на функциях и продвинутых темах."
        }
        val focus = when (s.interest) {
            "web" -> "Особое внимание: HTTP, REST API, JSON, SQLite и проекты «REST API» и «Бэкенд»."
            "bots" -> "Особое внимание: функции, JSON, HTTP и проект «Telegram-бот»."
            "data" -> "Особое внимание: списки, словари, файлы, JSON, SQLite и проект «Парсер»."
            "automation" -> "Особое внимание: файлы, модули, pathlib и проект «Файловое приложение»."
            "games" -> "Особое внимание: условия, циклы, random, ООП и проект «Калькулятор»."
            else -> "Проходите уровни по порядку — каждый опирается на предыдущий."
        }
        val goal = "$perDay мин в день: теория, 2–3 задачи и конспект в тетрадь"
        return StudyPlan(lessonsPerWeek, weeks, start, focus, goal)
    }
}

@Composable
fun OnboardingScreen(vm: AppViewModel, onDone: () -> Unit) {
    val course by vm.course.collectAsState()
    var step by rememberSaveable { mutableIntStateOf(0) }
    var name by rememberSaveable { mutableStateOf("") }
    var experience by rememberSaveable { mutableStateOf("none") }
    var minutes by rememberSaveable { mutableIntStateOf(30) }
    var goal by rememberSaveable { mutableStateOf("hobby") }
    var interest by rememberSaveable { mutableStateOf("general") }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { }
    val steps = 6

    Column(Modifier.fillMaxSize().padding(20.dp)) {
        LinearProgressIndicator(progress = { (step + 1f) / steps }, modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(16.dp))
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            when (step) {
                0 -> {
                    Text("🐍", style = MaterialTheme.typography.displayLarge)
                    Text("Добро пожаловать в Python Academy", style = MaterialTheme.typography.headlineSmall)
                    Text(
                        "Это ваш личный преподаватель Python: от первой строки кода до реальных проектов. " +
                            "Теория простым языком, настоящий Python прямо в телефоне, задачи с проверкой, конспекты для тетради и серия занятий 🔥.",
                        style = MaterialTheme.typography.bodyLarge,
                    )
                    Text("Ответьте на 4 вопроса — и мы составим план обучения.", style = MaterialTheme.typography.bodyLarge)
                    OutlinedTextField(name, { name = it.take(30) }, label = { Text("Как к вам обращаться? (необязательно)") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                }
                1 -> Question("Есть ли у вас опыт программирования?", SettingsLabels.experience, experience) { experience = it }
                2 -> Question(
                    "Сколько минут в день готовы заниматься?",
                    SettingsLabels.minutes.map { it.toString() to "$it минут" }, minutes.toString(),
                ) { minutes = it.toInt() }
                3 -> Question("Зачем вам Python?", SettingsLabels.goals, goal) { goal = it }
                4 -> Question("Что интереснее всего?", SettingsLabels.interests, interest) { interest = it }
                else -> {
                    val s = UserSettings(name = name.trim(), experience = experience, minutesPerDay = minutes, goal = goal, interest = interest)
                    val plan = remember(s, course) { PlanBuilder.build(s, course) }
                    Text("Ваш план обучения", style = MaterialTheme.typography.headlineSmall)
                    SectionCard(title = "Каждый день") { Text(plan.dailyGoal) }
                    SectionCard(title = "Темп") {
                        Text("≈ ${"%.1f".format(plan.lessonsPerWeek)} урока в неделю, весь курс — примерно за ${plan.weeksTotal} нед.")
                    }
                    SectionCard(title = "С чего начать") { Text(plan.startHint) }
                    SectionCard(title = "На что обратить внимание") { Text(plan.focus) }
                    Text("План можно изменить в любой момент в настройках профиля.", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
        }
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            if (step > 0) TextButton(onClick = { step-- }) { Text("Назад") }
            Spacer(Modifier.weight(1f))
            Button(onClick = {
                if (step < steps - 1) step++
                else {
                    val s = UserSettings(onboardingDone = true, name = name.trim(), experience = experience, minutesPerDay = minutes, goal = goal, interest = interest)
                    vm.saveSettings(s)
                    if (Build.VERSION.SDK_INT >= 33) permission.launch(Manifest.permission.POST_NOTIFICATIONS)
                    onDone()
                }
            }) { Text(if (step < steps - 1) "Далее" else "Начать обучение") }
        }
    }
}

@Composable
private fun Question(title: String, options: List<Pair<String, String>>, selected: String, onSelect: (String) -> Unit) {
    Text(title, style = MaterialTheme.typography.headlineSmall)
    options.forEach { (key, label) ->
        val isSel = key == selected
        Card(
            colors = CardDefaults.cardColors(containerColor = if (isSel) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceContainer),
            modifier = Modifier.fillMaxWidth().selectable(selected = isSel, onClick = { onSelect(key) }, role = Role.RadioButton),
        ) {
            Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                RadioButton(selected = isSel, onClick = null)
                Spacer(Modifier.padding(start = 8.dp))
                Text(label, style = MaterialTheme.typography.bodyLarge, fontWeight = if (isSel) FontWeight.SemiBold else FontWeight.Normal)
            }
        }
    }
}
