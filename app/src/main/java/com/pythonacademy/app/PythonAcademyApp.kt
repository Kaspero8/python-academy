package com.pythonacademy.app

import android.app.Application
import com.pythonacademy.app.widget.WidgetUpdater
import com.pythonacademy.app.work.Notifications
import com.pythonacademy.app.work.WorkScheduler
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

class PythonAcademyApp : Application() {
    lateinit var container: AppContainer
        private set

    val appScope = CoroutineScope(SupervisorJob() + Dispatchers.Default)

    override fun onCreate() {
        super.onCreate()
        container = AppContainer(this)
        container.progress.onChanged = { WidgetUpdater.updateAll(this) }
        Notifications.createChannels(this)
        appScope.launch {
            container.sync.ensureBuiltIn()
            container.progress.maintainStreak()
            WorkScheduler.scheduleAll(this@PythonAcademyApp, container.settings.current())
        }
    }
}

val android.content.Context.container: AppContainer
    get() = (applicationContext as PythonAcademyApp).container
