package com.pythonacademy.app.data.python

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.ServiceConnection
import android.os.Bundle
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.Message
import android.os.Messenger
import com.pythonacademy.app.data.content.TestCase
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withTimeoutOrNull
import kotlinx.serialization.Serializable
import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.json.Json
import java.util.concurrent.atomic.AtomicLong

@Serializable
data class PyError(
    val type: String,
    val message: String = "",
    val line: Int? = null,
    val traceback: String = "",
    val explanation: String = "",
    val fromCheck: Boolean = false,
)

@Serializable
data class RunResult(val stdout: String = "", val error: PyError? = null, val durationMs: Long = 0)

@Serializable
data class TestResult(
    val index: Int,
    val passed: Boolean,
    val stdin: String = "",
    val expected: String? = null,
    val got: String = "",
    val reason: String = "",
    val hidden: Boolean = false,
    val error: PyError? = null,
)

@Serializable
data class CheckResult(val passed: Int, val total: Int, val results: List<TestResult>) {
    val allPassed: Boolean get() = total > 0 && passed == total
}

@Serializable
private data class TestPayload(
    val stdin: String,
    val expected: String?,
    val assert: String?,
    val hidden: Boolean,
    val allowError: Boolean,
)

@Serializable
private data class InternalError(val internalError: String? = null)

/** События интерактивного запуска: вывод по мере появления и запрос строки для input(). */
interface RunListener {
    fun onOutput(text: String)
    fun onInputRequest(prompt: String)
}

/**
 * Настоящее выполнение Python-кода на устройстве через Chaquopy (CPython 3.13).
 *
 * Интерпретатор работает в отдельном процессе [PythonService]. Если программа
 * не останавливается сама (долгая операция внутри C-кода, нехватка памяти),
 * приложение завершает этот процесс — интерфейс и прогресс не страдают.
 * Ограничения песочницы (время, объём вывода, файлы, опасные модули) — в pa_runner.py.
 */
class PythonRunner(private val context: Context) {
    private val json = Json { ignoreUnknownKeys = true }
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    private val mutex = Mutex()
    private val connectLock = Mutex()
    private val runCounter = AtomicLong(0)

    @Volatile private var service: Messenger? = null
    @Volatile private var servicePid: Int = 0
    @Volatile private var connection: ServiceConnection? = null
    @Volatile private var current: Job? = null

    /** Текущее выполнение: id запуска, ожидание результата, слушатель. */
    private class Pending(val id: String, val listener: RunListener?) {
        val result = CompletableDeferred<String?>()
        @Volatile var waitingInput = false
        @Volatile var started = false
        @Volatile var stopRequested = false
        val output = StringBuilder()
    }

    @Volatile private var pending: Pending? = null

    @Volatile var currentRunId: String? = null
        private set

    private val replyHandler = object : Handler(Looper.getMainLooper()) {
        override fun handleMessage(msg: Message) {
            val id = msg.data.getString(PyProtocol.KEY_ID)
            when (msg.what) {
                PyProtocol.MSG_PID -> servicePid = msg.data.getInt(PyProtocol.KEY_PID)
                PyProtocol.MSG_STARTED -> pending?.takeIf { it.id == id }?.started = true
                PyProtocol.MSG_OUTPUT -> pending?.takeIf { it.id == id }?.let { p ->
                    val text = msg.data.getString(PyProtocol.KEY_TEXT).orEmpty()
                    p.output.append(text)
                    p.listener?.onOutput(text)
                }
                PyProtocol.MSG_INPUT_REQUEST -> pending?.takeIf { it.id == id }?.let { p ->
                    p.waitingInput = true
                    p.listener?.onInputRequest(msg.data.getString(PyProtocol.KEY_TEXT).orEmpty())
                }
                PyProtocol.MSG_RESULT -> pending?.takeIf { it.id == id }?.result?.complete(msg.data.getString(PyProtocol.KEY_JSON))
            }
        }
    }
    private val replyTo = Messenger(replyHandler)

    private suspend fun connect(): Messenger? {
        service?.let { return it }
        return connectLock.withLock {
            service ?: run {
                val ready = CompletableDeferred<Messenger?>()
                val conn = object : ServiceConnection {
                    override fun onServiceConnected(name: ComponentName?, binder: IBinder?) {
                        val m = Messenger(binder)
                        service = m
                        send(m, PyProtocol.MSG_HELLO, "hello")
                        ready.complete(m)
                    }

                    override fun onServiceDisconnected(name: ComponentName?) = onProcessGone()
                    override fun onBindingDied(name: ComponentName?) = onProcessGone()
                    override fun onNullBinding(name: ComponentName?) { ready.complete(null) }
                }
                val ok = context.bindService(Intent(context, PythonService::class.java), conn, Context.BIND_AUTO_CREATE)
                if (!ok) return@run null
                connection = conn
                withTimeoutOrNull(15_000) { ready.await() }
            }
        }
    }

    /** Процесс Python завершился (мы его остановили или системе не хватило памяти). */
    private fun onProcessGone() {
        service = null
        servicePid = 0
        connection?.let { runCatching { context.unbindService(it) } }
        connection = null
        pending?.result?.complete(null)
    }

    private fun send(to: Messenger, what: Int, id: String, fill: Bundle.() -> Unit = {}): Boolean {
        val m = Message.obtain(null, what)
        m.data = Bundle().apply { putString(PyProtocol.KEY_ID, id); fill() }
        m.replyTo = replyTo
        return runCatching { to.send(m) }.isSuccess
    }

    /** Завершает процесс Python: следующий запуск поднимет его заново. */
    private fun killProcess() {
        val pid = servicePid
        if (pid > 0 && pid != android.os.Process.myPid()) android.os.Process.killProcess(pid)
        onProcessGone()
    }

    /** Заранее запускает интерпретатор, чтобы первый запуск кода был быстрым. */
    suspend fun warmUp() {
        connect()?.let { send(it, PyProtocol.MSG_WARM_UP, "warm") }
    }

    /**
     * Выполняет запрос и ждёт ответа. Сторож: если ответа нет дольше [timeoutSec] + запас
     * (не считая ожидания ввода) или после «Стоп» программа не остановилась за 1,5 с,
     * процесс Python завершается принудительно.
     */
    private suspend fun execute(what: Int, timeoutSec: Double, listener: RunListener?, fill: Bundle.() -> Unit): Pair<String?, Pending> {
        val id = runCounter.incrementAndGet().toString()
        val p = Pending(id, listener)
        val m = connect() ?: return null to p
        pending = p
        currentRunId = id
        val watchdog = scope.launch {
            var startupMs = STARTUP_LIMIT_MS
            var budgetMs = (timeoutSec * 1000).toLong() + WATCHDOG_EXTRA_MS
            while (budgetMs > 0 && startupMs > 0) {
                delay(100)
                when {
                    !p.started -> startupMs -= 100
                    !p.waitingInput -> budgetMs -= 100
                }
            }
            killProcess()
        }
        current = watchdog
        try {
            if (!send(m, what, id, fill)) {
                onProcessGone()
                return null to p
            }
            return p.result.await() to p
        } finally {
            watchdog.cancel()
            pending = null
            currentRunId = null
            current = null
        }
    }

    private fun killedError(p: Pending): PyError =
        if (p.stopRequested) {
            PyError("StopExecution", "Остановлено пользователем",
                explanation = "Выполнение остановлено кнопкой «Стоп». Программа была занята долгой операцией, поэтому интерпретатор пришлось перезапустить.")
        } else {
            PyError("ProcessKilled", "Программа остановлена принудительно",
                explanation = "Программа работала слишком долго или ей не хватило памяти, и Python пришлось перезапустить. " +
                    "Проверьте циклы и размер данных: например, range(10**11) или список из миллиардов элементов телефону не по силам.")
        }

    suspend fun run(code: String, stdin: String = "", timeoutSec: Double = 5.0, listener: RunListener? = null): RunResult = mutex.withLock {
        val started = System.currentTimeMillis()
        val (raw, p) = execute(PyProtocol.MSG_RUN, timeoutSec, listener) {
            putString(PyProtocol.KEY_CODE, code)
            putString(PyProtocol.KEY_STDIN, stdin)
            putDouble(PyProtocol.KEY_TIMEOUT, timeoutSec)
            putBoolean(PyProtocol.KEY_INTERACTIVE, listener != null)
        }
        if (raw == null) {
            return@withLock RunResult(p.output.toString(), killedError(p), System.currentTimeMillis() - started)
        }
        internalError(raw)?.let {
            return@withLock RunResult(error = PyError("InternalError", it, explanation = "Не удалось выполнить код. Попробуйте ещё раз."))
        }
        runCatching { json.decodeFromString(RunResult.serializer(), raw) }
            .getOrElse { RunResult(error = PyError("InternalError", it.message ?: "", explanation = "Не удалось разобрать ответ интерпретатора.")) }
    }

    suspend fun check(code: String, tests: List<TestCase>, timeoutSec: Double = 3.0): CheckResult = mutex.withLock {
        val payload = json.encodeToString(
            ListSerializer(TestPayload.serializer()),
            tests.map { TestPayload(it.stdin, it.expected, it.assertCode, it.hidden, it.allowError) },
        )
        // Сторож рассчитан на все тесты сразу.
        val (raw, p) = execute(PyProtocol.MSG_CHECK, timeoutSec * tests.size.coerceAtLeast(1), null) {
            putString(PyProtocol.KEY_CODE, code)
            putString(PyProtocol.KEY_TESTS, payload)
            putDouble(PyProtocol.KEY_TIMEOUT, timeoutSec)
        }
        if (raw == null) {
            val e = killedError(p)
            return@withLock CheckResult(0, tests.size, listOf(TestResult(1, false, reason = e.explanation, error = e)))
        }
        internalError(raw)?.let {
            return@withLock CheckResult(0, tests.size, listOf(TestResult(1, false, reason = "Внутренняя ошибка проверки: $it")))
        }
        runCatching { json.decodeFromString(CheckResult.serializer(), raw) }
            .getOrElse { CheckResult(0, tests.size, listOf(TestResult(1, false, reason = "Внутренняя ошибка проверки: ${it.message}"))) }
    }

    /** Быстрая проверка синтаксиса (без выполнения). Пока выполняется программа — пропускается. */
    suspend fun syntaxCheck(code: String): PyError? {
        if (mutex.isLocked) return null
        return mutex.withLock {
            val (raw, _) = execute(PyProtocol.MSG_SYNTAX, 5.0, null) { putString(PyProtocol.KEY_CODE, code) }
            if (raw == null || raw == "null" || internalError(raw) != null) null
            else runCatching { json.decodeFromString(PyError.serializer(), raw) }.getOrNull()
        }
    }

    /** Передаёт строку, которую ждёт input(). null — конец ввода (программа остановится). */
    fun provideInput(line: String?) {
        val p = pending ?: return
        val m = service ?: return
        p.waitingInput = false
        send(m, PyProtocol.MSG_INPUT, p.id) {
            if (line == null) putBoolean(PyProtocol.KEY_EOF, true) else putString(PyProtocol.KEY_LINE, line)
        }
    }

    /** Останавливает выполняющуюся программу (работает из любого потока). */
    fun stop() {
        val p = pending ?: return
        p.stopRequested = true
        p.waitingInput = false
        service?.let { send(it, PyProtocol.MSG_STOP, p.id) }
        scope.launch {
            delay(STOP_GRACE_MS)
            if (pending === p && !p.result.isCompleted) killProcess()
        }
    }

    private fun internalError(raw: String): String? =
        if (raw.startsWith("{\"internalError\"")) runCatching { json.decodeFromString(InternalError.serializer(), raw).internalError }.getOrNull()
        else null

    companion object {
        const val STOP_GRACE_MS = 1500L
        const val WATCHDOG_EXTRA_MS = 3000L
        /** Первый запуск интерпретатора распаковывает стандартную библиотеку и может занять время. */
        const val STARTUP_LIMIT_MS = 90_000L

        /** Нормализация вывода так же, как в pa_runner.normalize_output. */
        fun normalize(text: String): String =
            text.replace("\r\n", "\n").split("\n").map { it.trimEnd() }.dropLastWhile { it.isEmpty() }.joinToString("\n")
    }
}
