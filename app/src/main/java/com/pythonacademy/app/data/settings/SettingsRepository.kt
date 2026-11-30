package com.pythonacademy.app.data.settings

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.serialization.Serializable

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "settings")

@Serializable
data class UserSettings(
    val onboardingDone: Boolean = false,
    val name: String = "",
    /** none | little | some */
    val experience: String = "none",
    val minutesPerDay: Int = 30,
    /** job | study | automation | hobby */
    val goal: String = "hobby",
    /** web | bots | data | automation | games | general */
    val interest: String = "general",
    /** system | light | dark */
    val theme: String = "system",
    val reminderEnabled: Boolean = true,
    val reminderHour: Int = 19,
    val reminderMinute: Int = 0,
    val editorFontSize: Int = 14,
    val autoSync: Boolean = true,
)

class SettingsRepository(private val context: Context) {
    private object K {
        val onboarding = booleanPreferencesKey("onboarding_done")
        val name = stringPreferencesKey("name")
        val experience = stringPreferencesKey("experience")
        val minutes = intPreferencesKey("minutes_per_day")
        val goal = stringPreferencesKey("goal")
        val interest = stringPreferencesKey("interest")
        val theme = stringPreferencesKey("theme")
        val reminder = booleanPreferencesKey("reminder_enabled")
        val reminderHour = intPreferencesKey("reminder_hour")
        val reminderMinute = intPreferencesKey("reminder_minute")
        val fontSize = intPreferencesKey("editor_font_size")
        val autoSync = booleanPreferencesKey("auto_sync")
    }

    val settings: Flow<UserSettings> = context.dataStore.data.map { p ->
        val d = UserSettings()
        UserSettings(
            onboardingDone = p[K.onboarding] ?: d.onboardingDone,
            name = p[K.name] ?: d.name,
            experience = p[K.experience] ?: d.experience,
            minutesPerDay = p[K.minutes] ?: d.minutesPerDay,
            goal = p[K.goal] ?: d.goal,
            interest = p[K.interest] ?: d.interest,
            theme = p[K.theme] ?: d.theme,
            reminderEnabled = p[K.reminder] ?: d.reminderEnabled,
            reminderHour = p[K.reminderHour] ?: d.reminderHour,
            reminderMinute = p[K.reminderMinute] ?: d.reminderMinute,
            editorFontSize = p[K.fontSize] ?: d.editorFontSize,
            autoSync = p[K.autoSync] ?: d.autoSync,
        )
    }

    suspend fun current(): UserSettings = settings.first()

    suspend fun save(s: UserSettings) {
        context.dataStore.edit { p ->
            p[K.onboarding] = s.onboardingDone
            p[K.name] = s.name
            p[K.experience] = s.experience
            p[K.minutes] = s.minutesPerDay
            p[K.goal] = s.goal
            p[K.interest] = s.interest
            p[K.theme] = s.theme
            p[K.reminder] = s.reminderEnabled
            p[K.reminderHour] = s.reminderHour
            p[K.reminderMinute] = s.reminderMinute
            p[K.fontSize] = s.editorFontSize
            p[K.autoSync] = s.autoSync
        }
    }

    suspend fun update(block: (UserSettings) -> UserSettings) = save(block(current()))
}

object SettingsLabels {
    val experience = listOf(
        "none" to "Никогда не программировал",
        "little" to "Немного пробовал",
        "some" to "Уже пишу простые программы",
    )
    val minutes = listOf(15, 30, 45, 60)
    val goals = listOf(
        "job" to "Найти работу программистом",
        "study" to "Учёба / экзамены",
        "automation" to "Автоматизировать свои задачи",
        "hobby" to "Для себя, из интереса",
    )
    val interests = listOf(
        "general" to "Пока не знаю — всё понемногу",
        "web" to "Сайты и бэкенд",
        "bots" to "Боты (Telegram)",
        "data" to "Работа с данными",
        "automation" to "Скрипты и автоматизация",
        "games" to "Простые игры и логика",
    )
    fun of(list: List<Pair<String, String>>, key: String) = list.firstOrNull { it.first == key }?.second ?: key
}
