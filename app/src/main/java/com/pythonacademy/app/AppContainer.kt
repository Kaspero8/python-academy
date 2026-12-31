package com.pythonacademy.app

import android.content.Context
import android.os.SystemClock
import android.provider.Settings
import com.pythonacademy.app.data.backup.BackupManager
import com.pythonacademy.app.data.cloud.CloudSync
import com.pythonacademy.app.data.cloud.GoogleAuth
import com.pythonacademy.app.data.content.ContentRepository
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.data.db.MetaEntity
import com.pythonacademy.app.data.python.PythonRunner
import com.pythonacademy.app.data.settings.SettingsRepository
import com.pythonacademy.app.data.sync.SyncRepository
import com.pythonacademy.app.domain.ClockSnapshot
import com.pythonacademy.app.domain.ClockStore
import com.pythonacademy.app.domain.DailyRepository
import com.pythonacademy.app.domain.ProgressRepository
import com.pythonacademy.app.domain.TrustedClock

/** Ручное внедрение зависимостей: один экземпляр каждого репозитория на приложение. */
class AppContainer(context: Context) {
    private val app = context.applicationContext
    val db = AppDatabase.get(app)
    val content = ContentRepository(app)
    val settings = SettingsRepository(app)
    val runner = PythonRunner(app)

    private val clockStore = object : ClockStore {
        override suspend fun read(): ClockSnapshot? {
            val t = db.meta().get("clock_trusted")?.toLongOrNull() ?: return null
            val e = db.meta().get("clock_elapsed")?.toLongOrNull() ?: return null
            val b = db.meta().get("clock_boot") ?: return null
            return ClockSnapshot(t, e, b)
        }

        override suspend fun write(s: ClockSnapshot) {
            db.meta().insertAll(
                listOf(
                    MetaEntity("clock_trusted", s.trustedMs.toString()),
                    MetaEntity("clock_elapsed", s.elapsedMs.toString()),
                    MetaEntity("clock_boot", s.bootId),
                ),
            )
        }
    }

    val clock = TrustedClock(
        store = clockStore,
        elapsed = { SystemClock.elapsedRealtime() },
        bootId = {
            runCatching { Settings.Global.getInt(app.contentResolver, Settings.Global.BOOT_COUNT).toString() }
                .getOrElse { // запасной вариант: момент загрузки, округлённый до минуты
                    ((System.currentTimeMillis() - SystemClock.elapsedRealtime()) / 60_000).toString()
                }
        },
    )

    val progress = ProgressRepository(db, content, clock)
    val daily = DailyRepository(db, content, progress)
    val sync = SyncRepository(db, content, app.filesDir)
    val backup = BackupManager(app, db, settings)
    val cloud = CloudSync(db, settings, progress, GoogleAuth(app), app.filesDir)
}
