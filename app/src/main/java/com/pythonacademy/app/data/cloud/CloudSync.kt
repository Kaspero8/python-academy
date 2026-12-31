package com.pythonacademy.app.data.cloud

import android.app.PendingIntent
import android.content.Intent
import androidx.room.withTransaction
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.data.db.MetaEntity
import com.pythonacademy.app.data.settings.SettingsRepository
import com.pythonacademy.app.domain.ProgressRepository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import java.io.File
import java.util.UUID

data class CloudState(
    /** null — вход не выполнен. */
    val email: String? = null,
    val busy: Boolean = false,
    val lastAt: Long = 0,
    val error: String? = null,
    val needLogin: Boolean = false,
)

/** Синхронизация прогресса через скрытую папку приложения на Google Диске. */
class CloudSync(
    private val db: AppDatabase,
    private val settings: SettingsRepository,
    private val progress: ProgressRepository,
    private val auth: GoogleAuth,
    filesDir: File,
    drive: DriveClient? = null,
) {
    private val store = ProgressStore(db)
    private val baseFile = File(filesDir, "gsync-base.json")
    private val mutex = Mutex()
    private var pending: Job? = null

    /** Ключ сразу после входа, пока адрес аккаунта ещё не известен. */
    @Volatile private var freshToken: String? = null

    private val drive = drive ?: DriveClient(object : TokenSource {
        override suspend fun token(): String {
            freshToken?.let { return it }
            val email = db.meta().get(ProgressStore.KEY_EMAIL).orEmpty()
            return when (val step = if (email.isEmpty()) null else auth.authorize(email)) {
                is GoogleAuth.Step.Token -> step.value
                // Окно Google можно показать только по нажатию, не в фоне.
                else -> throw CloudException(DriveClient.RELOGIN, CloudException.Kind.LOGIN)
            }
        }

        override suspend fun forget(token: String) {
            freshToken = null
            auth.forget(token)
        }
    })

    private val _state = MutableStateFlow(CloudState())
    val state: StateFlow<CloudState> = _state

    /** Вызывается после записи прогресса с другого устройства (обновление виджетов). */
    var onApplied: (suspend () -> Unit)? = null

    suspend fun load() {
        val email = db.meta().get(ProgressStore.KEY_EMAIL)?.takeIf { it.isNotEmpty() }
        _state.update { it.copy(email = email) }
    }

    // ------------------------------------------------------------------ вход

    /** Начинает вход. Возвращает окно Google, которое нужно показать, или null, если вход уже закончен. */
    suspend fun signIn(): PendingIntent? = try {
        when (val step = auth.authorize(null)) {
            is GoogleAuth.Step.Ask -> step.intent
            is GoogleAuth.Step.Token -> null.also { enter(step.value) }
        }
    } catch (e: Exception) {
        null.also { fail(e) }
    }

    suspend fun finishSignIn(data: Intent?) {
        try {
            enter(auth.finish(data))
        } catch (e: Exception) {
            fail(e)
        }
    }

    private suspend fun enter(token: String) {
        freshToken = token
        try {
            val user = drive.user()
            db.meta().insertAll(listOf(MetaEntity(ProgressStore.KEY_EMAIL, user.emailAddress), MetaEntity(ProgressStore.KEY_ACCOUNT, user.permissionId)))
            _state.value = CloudState(email = user.emailAddress)
            sync()
        } finally {
            freshToken = null
        }
    }

    /** Забывает вход на этом телефоне. Доступ у Google не отзываем: он общий, и компьютер вышел бы тоже. */
    suspend fun signOut() = mutex.withLock {
        pending?.cancel()
        db.meta().put(MetaEntity(ProgressStore.KEY_EMAIL, ""))
        _state.value = CloudState()
    }

    // ------------------------------------------------------------------ синхронизация

    /** Прогресс изменился: отправим его чуть позже, чтобы не ходить в сеть после каждого ответа. */
    fun soon(scope: CoroutineScope) {
        if (_state.value.email == null || pending?.isActive == true) return
        pending = scope.launch {
            delay(AFTER_CHANGE_MS)
            // Дальше синхронизация идёт сама по себе: новое изменение может запланировать следующую.
            pending = null
            sync()
        }
    }

    /** При открытии приложения, не чаще раза в минуту. */
    suspend fun onOpen() {
        if (System.currentTimeMillis() - _state.value.lastAt > ON_OPEN_MS) sync()
    }

    /** @return false, если синхронизировать не получилось и стоит попробовать позже. */
    suspend fun sync(): Boolean = mutex.withLock {
        if (_state.value.email == null) load()
        if (_state.value.email == null) return@withLock true
        _state.update { it.copy(busy = true) }
        try {
            run()
            _state.update { it.copy(busy = false, error = null, needLogin = false, lastAt = System.currentTimeMillis()) }
            true
        } catch (e: Exception) {
            fail(e)
            (e as? CloudException)?.kind != CloudException.Kind.OFFLINE
        } finally {
            _state.update { it.copy(busy = false) }
        }
    }

    /** Ошибка синхронизации не должна мешать заниматься: показываем её в настройках и продолжаем. */
    private fun fail(e: Exception) {
        if (e is CancellationException) throw e
        val kind = (e as? CloudException)?.kind
        if (kind == CloudException.Kind.CANCELLED) return
        // check() и error() в ProgressDoc тоже дают текст для человека.
        val text = if (e is CloudException || e is IllegalStateException) e.message else null
        _state.update { it.copy(error = text ?: "Не удалось синхронизировать", needLogin = kind == CloudException.Kind.LOGIN) }
    }

    private suspend fun run() {
        repeat(4) {
            val files = drive.list()
            val docs = files.map { ProgressDoc.parse(drive.read(it)) }
            val remote = docs.reduceOrNull { all, extra -> ProgressMerge.merge(null, extra, all) }
            val local = store.read(settings.current().name)
            val merged = if (remote == null) local else ProgressMerge.merge(loadBase(), local, remote)
            if (docs.size == 1 && merged == docs[0] || drive.write(merged.toJson(), files)) {
                apply(local, merged)
                return
            }
        }
        throw CloudException("Прогресс сейчас сохраняет другое устройство. Попробуйте через минуту")
    }

    private suspend fun apply(local: ProgressDoc, merged: ProgressDoc) {
        val rev = UUID.randomUUID().toString()
        val name = settings.current().name
        // Пока файл сохранялся, человек мог решить ещё задачу: накладываем результат поверх текущих данных.
        val result = db.withTransaction {
            val current = store.read(name)
            val result = ProgressMerge.merge(local, current, merged)
            if (result != current) store.write(result)
            db.meta().put(MetaEntity(ProgressStore.KEY_REV, rev))
            result
        }
        saveBase(rev, merged)
        if (result.name != name) settings.update { it.copy(name = result.name) }
        // На другом устройстве могли закрыться пропуски и открыться достижения.
        progress.maintainStreak()
        progress.checkAchievements()
        onApplied?.invoke()
    }

    private suspend fun loadBase(): ProgressDoc? = withContext(Dispatchers.IO) {
        val tag = "${db.meta().get(ProgressStore.KEY_REV)} ${db.meta().get(ProgressStore.KEY_ACCOUNT)}"
        runCatching {
            val (head, text) = baseFile.readText().split('\n', limit = 2)
            if (head == tag) ProgressDoc.parse(text) else null
        }.getOrNull()
    }

    private suspend fun saveBase(rev: String, doc: ProgressDoc) = withContext(Dispatchers.IO) {
        baseFile.writeText("$rev ${db.meta().get(ProgressStore.KEY_ACCOUNT)}\n${doc.toJson()}")
    }

    companion object {
        private const val AFTER_CHANGE_MS = 20_000L
        private const val ON_OPEN_MS = 60_000L
    }
}
