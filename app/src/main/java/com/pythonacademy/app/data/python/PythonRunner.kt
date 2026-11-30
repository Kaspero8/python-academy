package com.pythonacademy.app.data.python

import android.content.Context
import com.chaquo.python.PyObject
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import com.pythonacademy.app.data.content.TestCase
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.launch
import java.util.concurrent.Executors
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import kotlinx.serialization.builtins.ListSerializer
import kotlinx.serialization.json.Json
import java.io.File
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

/**
 * Настоящее выполнение Python-кода на устройстве через Chaquopy (CPython 3.13).
 * Код выполняется в изолированном окружении модуля pa_runner: ограничение времени,
 * объёма вывода, доступ к файлам только внутри песочницы приложения,
 * запрет subprocess/ctypes и доступа к Java.
 */
class PythonRunner(private val context: Context) {
    private val json = Json { ignoreUnknownKeys = true }

    /**
     * Отдельный поток с фоновым приоритетом: тяжёлая пользовательская программа
     * не отнимает процессор у интерфейса.
     */
    private val pyDispatcher = Executors.newSingleThreadExecutor { r ->
        Thread({
            android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_BACKGROUND)
            r.run()
        }, "python-runner")
    }.asCoroutineDispatcher()
    private val stopScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val mutex = Mutex()
    private val runCounter = AtomicLong(0)
    @Volatile private var module: PyObject? = null
    @Volatile var currentRunId: String? = null
        private set

    private fun mod(): PyObject = module ?: synchronized(this) {
        module ?: run {
            if (!Python.isStarted()) Python.start(AndroidPlatform(context.applicationContext))
            val m = Python.getInstance().getModule("pa_runner")
            val sandbox = File(context.filesDir, "sandbox").apply { mkdirs() }
            m.callAttr("set_sandbox", sandbox.absolutePath)
            module = m
            m
        }
    }

    /** Заранее запускает интерпретатор, чтобы первый запуск кода был быстрым. */
    suspend fun warmUp() = withContext(pyDispatcher) { runCatching { mod() } }

    suspend fun run(code: String, stdin: String = "", timeoutSec: Double = 5.0): RunResult = mutex.withLock {
        withContext(pyDispatcher) {
            val id = runCounter.incrementAndGet().toString()
            currentRunId = id
            try {
                val raw = mod().callAttr("run", code, stdin, timeoutSec, id).toString()
                json.decodeFromString(RunResult.serializer(), raw)
            } catch (t: Throwable) {
                RunResult(error = PyError("InternalError", t.message ?: "Ошибка интерпретатора",
                    explanation = "Не удалось выполнить код. Попробуйте ещё раз."))
            } finally {
                currentRunId = null
            }
        }
    }

    suspend fun check(code: String, tests: List<TestCase>, timeoutSec: Double = 3.0): CheckResult = mutex.withLock {
        withContext(pyDispatcher) {
            val id = runCounter.incrementAndGet().toString()
            currentRunId = id
            val payload = json.encodeToString(
                ListSerializer(TestPayload.serializer()),
                tests.map { TestPayload(it.stdin, it.expected, it.assertCode, it.hidden, it.allowError) },
            )
            try {
                val raw = mod().callAttr("check", code, payload, timeoutSec, id).toString()
                json.decodeFromString(CheckResult.serializer(), raw)
            } catch (t: Throwable) {
                CheckResult(0, tests.size, listOf(TestResult(1, false, reason = "Внутренняя ошибка проверки: ${t.message}")))
            } finally {
                currentRunId = null
            }
        }
    }

    /** Мгновенная проверка синтаксиса (без выполнения). */
    suspend fun syntaxCheck(code: String): PyError? = withContext(pyDispatcher) {
        runCatching {
            val raw = mod().callAttr("syntax_check", code).toString()
            if (raw == "null") null else json.decodeFromString(PyError.serializer(), raw)
        }.getOrNull()
    }

    /** Останавливает выполняющуюся программу (работает из любого потока). */
    fun stop() {
        val id = currentRunId ?: return
        // Не блокируем главный поток ожиданием GIL.
        stopScope.launch { runCatching { mod().callAttr("request_stop", id) } }
    }

    companion object {
        /** Нормализация вывода так же, как в pa_runner.normalize_output. */
        fun normalize(text: String): String =
            text.replace("\r\n", "\n").split("\n").map { it.trimEnd() }.dropLastWhile { it.isEmpty() }.joinToString("\n")
    }
}
