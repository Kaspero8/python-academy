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
        // В процессе :python работает только интерпретатор — база, виджеты и фоновые задачи там не нужны.
        if (isPythonProcess()) return
        container = AppContainer(this)
        container.progress.onChanged = {
            WidgetUpdater.updateAll(this)
            container.cloud.soon(appScope)
        }
        container.cloud.onApplied = { WidgetUpdater.updateAll(this) }
        Notifications.createChannels(this)
        appScope.launch {
            container.sync.ensureBuiltIn()
            container.progress.maintainStreak()
            container.cloud.load()
            WorkScheduler.scheduleAll(this@PythonAcademyApp, container.settings.current())
        }
    }

    private fun isPythonProcess(): Boolean {
        val name = if (android.os.Build.VERSION.SDK_INT >= 28) {
            getProcessName()
        } else {
            runCatching { java.io.File("/proc/self/cmdline").readText().trim(Char(0)) }.getOrDefault("")
        }
        return name.endsWith(":python")
    }
}

val android.content.Context.container: AppContainer
    get() = (applicationContext as PythonAcademyApp).container
