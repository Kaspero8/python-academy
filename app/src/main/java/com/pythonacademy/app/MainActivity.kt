package com.pythonacademy.app

import android.content.Intent
import android.os.Bundle
import android.os.SystemClock
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.lifecycle.lifecycleScope
import com.pythonacademy.app.ui.AppViewModel
import com.pythonacademy.app.ui.navigation.AppRoot
import com.pythonacademy.app.ui.navigation.DeepLink
import com.pythonacademy.app.ui.theme.PythonAcademyTheme
import com.pythonacademy.app.widget.WidgetUpdater
import com.pythonacademy.app.work.WorkScheduler
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.flow.receiveAsFlow
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    private val vm: AppViewModel by viewModels()
    private val deepLinks = Channel<DeepLink>(Channel.BUFFERED)
    private var resumedAt = 0L

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        if (savedInstanceState == null) handleIntent(intent)
        setContent {
            val settings by vm.settings.collectAsState()
            PythonAcademyTheme(themeMode = settings?.theme ?: "system") {
                AppRoot(vm, deepLinks.receiveAsFlow())
            }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        handleIntent(intent)
    }

    private fun handleIntent(intent: Intent?) {
        val uri = intent?.data ?: return
        if (uri.scheme != "pythonacademy") return
        val link = when (uri.host) {
            "continue" -> DeepLink.Continue
            "daily" -> DeepLink.Daily
            "note" -> DeepLink.Note
            "streak" -> DeepLink.Streak
            "lesson" -> uri.pathSegments.firstOrNull()?.let { DeepLink.Lesson(it) }
            else -> null
        } ?: return
        deepLinks.trySend(link)
    }

    override fun onResume() {
        super.onResume()
        resumedAt = SystemClock.elapsedRealtime()
        vm.refreshDay()
        val app = application as PythonAcademyApp
        app.appScope.launch { app.container.cloud.onOpen() }
    }

    override fun onPause() {
        super.onPause()
        // Учитываем время, проведённое в приложении (по монотонным часам).
        val seconds = (SystemClock.elapsedRealtime() - resumedAt) / 1000
        if (resumedAt > 0 && seconds > 0) vm.addStudyTime(seconds)
        resumedAt = 0
        // Последние изменения отправит фоновая задача: само приложение система может сразу остановить.
        if (vm.c.cloud.state.value.email != null) WorkScheduler.cloudSync(applicationContext)
        lifecycleScope.launch { WidgetUpdater.updateAll(applicationContext) }
    }
}
