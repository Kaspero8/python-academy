package com.pythonacademy.app.work

import com.pythonacademy.app.R
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import com.pythonacademy.app.PythonAcademyApp
import com.pythonacademy.app.container
import com.pythonacademy.app.data.settings.UserSettings
import com.pythonacademy.app.domain.StreakCalculator
import com.pythonacademy.app.domain.StreakStatus
import com.pythonacademy.app.widget.WidgetUpdater
import kotlinx.coroutines.launch
import java.time.Duration
import java.time.LocalDateTime
import java.util.concurrent.TimeUnit

object WorkScheduler {
    private const val MAINTENANCE = "maintenance"
    private const val REMINDER = "reminder"
    private const val SYNC = "sync"
    private const val CLOUD = "cloud_sync"

    fun scheduleAll(context: Context, s: UserSettings) {
        val wm = WorkManager.getInstance(context)
        wm.enqueueUniquePeriodicWork(
            MAINTENANCE, ExistingPeriodicWorkPolicy.KEEP,
            PeriodicWorkRequestBuilder<MaintenanceWorker>(3, TimeUnit.HOURS).build(),
        )
        if (s.autoSync) {
            wm.enqueueUniquePeriodicWork(
                SYNC, ExistingPeriodicWorkPolicy.KEEP,
                PeriodicWorkRequestBuilder<SyncWorker>(7, TimeUnit.DAYS)
                    .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
                    .build(),
            )
        } else {
            wm.cancelUniqueWork(SYNC)
        }
        scheduleReminder(context, s)
    }

    fun scheduleReminder(context: Context, s: UserSettings) {
        val wm = WorkManager.getInstance(context)
        if (!s.reminderEnabled) {
            wm.cancelUniqueWork(REMINDER)
            return
        }
        val now = LocalDateTime.now()
        var next = now.withHour(s.reminderHour).withMinute(s.reminderMinute).withSecond(0).withNano(0)
        if (!next.isAfter(now.plusSeconds(30))) next = next.plusDays(1)
        val delay = Duration.between(now, next).toMillis()
        wm.enqueueUniqueWork(
            REMINDER, ExistingWorkPolicy.REPLACE,
            OneTimeWorkRequestBuilder<ReminderWorker>().setInitialDelay(delay, TimeUnit.MILLISECONDS).build(),
        )
    }

    /** Отправляет прогресс на Google Диск после выхода из приложения, как только есть сеть. */
    fun cloudSync(context: Context) {
        WorkManager.getInstance(context).enqueueUniqueWork(
            CLOUD, ExistingWorkPolicy.REPLACE,
            OneTimeWorkRequestBuilder<CloudSyncWorker>()
                .setInitialDelay(3, TimeUnit.SECONDS)
                .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
                .build(),
        )
    }

    fun syncNow(context: Context) {
        WorkManager.getInstance(context).enqueueUniqueWork(
            "sync_now", ExistingWorkPolicy.KEEP,
            OneTimeWorkRequestBuilder<SyncWorker>()
                .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
                .build(),
        )
    }
}

/** Применяет заморозки серии, готовит задание дня и обновляет виджеты. */
class MaintenanceWorker(ctx: Context, params: WorkerParameters) : CoroutineWorker(ctx, params) {
    override suspend fun doWork(): Result {
        val c = applicationContext.container
        c.progress.maintainStreak()
        runCatching { c.daily.today() }
        WidgetUpdater.updateAll(applicationContext)
        return Result.success()
    }
}

class ReminderWorker(ctx: Context, params: WorkerParameters) : CoroutineWorker(ctx, params) {
    override suspend fun doWork(): Result {
        val c = applicationContext.container
        val s = c.settings.current()
        if (s.reminderEnabled) {
            c.progress.maintainStreak()
            val sum = c.progress.snapshot()
            val st = sum.streak
            if (!st.todayDone) {
                val (title, text) = when (st.status) {
                    StreakStatus.AT_RISK -> "Серия ${st.current} ${StreakCalculator.daysWord(st.current)} под угрозой" to
                        "Решите одну задачу или пройдите урок, чтобы сохранить серию. Сегодня по плану: ${s.minutesPerDay} мин."
                    StreakStatus.BROKEN -> "Начнём новую серию?" to "Серия прервалась, но рекорд ${st.longest} ${StreakCalculator.daysWord(st.longest)} остаётся. Одна задача — и серия снова идёт."
                    else -> "Время для Python" to "Продолжите урок «${sum.currentLesson.title}». Это займёт ${s.minutesPerDay} минут."
                }
                Notifications.showReminder(applicationContext, title, text, if (st.status == StreakStatus.AT_RISK) R.drawable.emoji_fire else R.drawable.emoji_snake)
            }
        }
        WorkScheduler.scheduleReminder(applicationContext, s)
        return Result.success()
    }
}

class SyncWorker(ctx: Context, params: WorkerParameters) : CoroutineWorker(ctx, params) {
    override suspend fun doWork(): Result {
        val c = applicationContext.container
        val report = c.sync.sync(c.clock.nowMs())
        return if (report.added == 0 && report.latestPython == null && runAttemptCount < 3) Result.retry() else Result.success()
    }
}

class CloudSyncWorker(ctx: Context, params: WorkerParameters) : CoroutineWorker(ctx, params) {
    override suspend fun doWork(): Result =
        if (applicationContext.container.cloud.sync() || runAttemptCount >= 5) Result.success() else Result.retry()
}

/** После перезагрузки, смены времени или часового пояса — перепланировать работу и обновить виджеты. */
class SystemEventsReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val app = context.applicationContext as PythonAcademyApp
        val pending = goAsync()
        app.appScope.launch {
            try {
                WorkScheduler.scheduleAll(context, app.container.settings.current())
                app.container.progress.maintainStreak()
                WidgetUpdater.updateAll(context)
            } finally {
                pending.finish()
            }
        }
    }
}
