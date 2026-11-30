package com.pythonacademy.app.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.pythonacademy.app.container
import com.pythonacademy.app.data.content.Course
import com.pythonacademy.app.data.settings.UserSettings
import com.pythonacademy.app.domain.DailyState
import com.pythonacademy.app.domain.Reward
import com.pythonacademy.app.domain.Summary
import com.pythonacademy.app.work.WorkScheduler
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

/** Общее состояние приложения: настройки, курс, сводка прогресса, задание дня. */
@OptIn(ExperimentalCoroutinesApi::class)
class AppViewModel(app: Application) : AndroidViewModel(app) {
    val c = app.container

    val settings: StateFlow<UserSettings?> = c.settings.settings.stateIn(viewModelScope, SharingStarted.Eagerly, null)

    private val _course = MutableStateFlow<Course?>(null)
    val course: StateFlow<Course?> = _course

    private val today = MutableStateFlow<Long?>(null)

    val summary: StateFlow<Summary?> = combine(_course.filterNotNull(), today.filterNotNull()) { course, day -> course to day }
        .flatMapLatest { (course, day) -> c.progress.summary(course, day) }
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    private val _daily = MutableStateFlow<DailyState?>(null)
    val daily: StateFlow<DailyState?> = _daily

    val rewards: SharedFlow<Reward> = c.progress.rewards

    init {
        viewModelScope.launch {
            _course.value = c.content.course()
            refreshDay()
        }
        viewModelScope.launch { c.runner.warmUp() }
        viewModelScope.launch {
            summary.collect { if (it != null) _daily.value = runCatching { c.daily.today() }.getOrNull() }
        }
    }

    /** Вызывается при возвращении в приложение: мог наступить новый день. */
    fun refreshDay() {
        viewModelScope.launch {
            c.progress.maintainStreak()
            today.value = c.clock.today()
            _daily.value = runCatching { c.daily.today() }.getOrNull()
        }
    }

    fun answerDaily(position: Int) {
        viewModelScope.launch { _daily.value = c.daily.answer(position) }
    }

    fun saveSettings(s: UserSettings) {
        viewModelScope.launch {
            c.settings.save(s)
            WorkScheduler.scheduleAll(getApplication(), s)
        }
    }

    /** Код, который нужно открыть в редакторе (из примера урока). */
    val editorSeed = MutableStateFlow<String?>(null)

    fun addStudyTime(seconds: Long) {
        viewModelScope.launch { c.progress.addStudyTime(seconds) }
    }
}
