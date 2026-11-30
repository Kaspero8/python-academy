package com.pythonacademy.app.data.python

import android.app.Service
import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.HandlerThread
import android.os.IBinder
import android.os.Message
import android.os.Messenger
import android.os.RemoteException
import com.chaquo.python.PyObject
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import java.io.File
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import java.util.concurrent.LinkedBlockingQueue

/**
 * Интерпретатор Python в отдельном процессе (android:process=":python").
 *
 * Зачем отдельный процесс: settrace не может прервать долгую операцию внутри C-кода
 * (например, sum(range(10**11))), а нехватка памяти в пользовательской программе
 * не должна ронять интерфейс. Приложение в таком случае просто завершает этот процесс
 * (см. [PythonRunner]) и при следующем запуске поднимает его заново.
 *
 * Обмен сообщениями — через [Messenger]; протокол описан в [PyProtocol].
 */
class PythonService : Service() {
    private lateinit var thread: HandlerThread
    private lateinit var messenger: Messenger

    /** Python выполняется в одном потоке с фоновым приоритетом. */
    private val pyExecutor = Executors.newSingleThreadExecutor { r ->
        Thread({
            android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_BACKGROUND)
            r.run()
        }, "python-runner").apply { isDaemon = true }
    }

    /** Запрос остановки требует GIL, поэтому отправляется из отдельного потока. */
    private val stopExecutor = Executors.newSingleThreadExecutor()
    private val bridges = ConcurrentHashMap<String, Bridge>()
    @Volatile private var module: PyObject? = null

    override fun onCreate() {
        super.onCreate()
        thread = HandlerThread("python-ipc").apply { start() }
        messenger = Messenger(IncomingHandler(thread))
    }

    override fun onBind(intent: Intent?): IBinder = messenger.binder

    override fun onDestroy() {
        bridges.values.forEach { it.close() }
        thread.quitSafely()
        super.onDestroy()
    }

    private fun mod(): PyObject = module ?: synchronized(this) {
        module ?: run {
            if (!Python.isStarted()) Python.start(AndroidPlatform(applicationContext))
            val m = Python.getInstance().getModule("pa_runner")
            val sandbox = File(filesDir, "sandbox").apply { mkdirs() }
            m.callAttr("set_sandbox", sandbox.absolutePath)
            module = m
            m
        }
    }

    private inner class IncomingHandler(t: HandlerThread) : Handler(t.looper) {
        override fun handleMessage(msg: Message) {
            val reply = msg.replyTo
            val data = msg.data
            val id = data.getString(PyProtocol.KEY_ID) ?: ""
            when (msg.what) {
                PyProtocol.MSG_HELLO -> send(reply, PyProtocol.MSG_PID, id) {
                    putInt(PyProtocol.KEY_PID, android.os.Process.myPid())
                }
                PyProtocol.MSG_WARM_UP -> pyExecutor.execute { runCatching { mod() } }
                PyProtocol.MSG_RUN -> {
                    val bridge = if (data.getBoolean(PyProtocol.KEY_INTERACTIVE)) Bridge(id, reply).also { bridges[id] = it } else null
                    val code = data.getString(PyProtocol.KEY_CODE).orEmpty()
                    val stdin = data.getString(PyProtocol.KEY_STDIN).orEmpty()
                    val timeout = data.getDouble(PyProtocol.KEY_TIMEOUT, 5.0)
                    pyExecutor.execute {
                        val result = guarded { started(reply, id).callAttr("run", code, stdin, timeout, id, bridge).toString() }
                        bridges.remove(id)
                        send(reply, PyProtocol.MSG_RESULT, id) { putString(PyProtocol.KEY_JSON, result) }
                    }
                }
                PyProtocol.MSG_CHECK -> {
                    val code = data.getString(PyProtocol.KEY_CODE).orEmpty()
                    val tests = data.getString(PyProtocol.KEY_TESTS).orEmpty()
                    val timeout = data.getDouble(PyProtocol.KEY_TIMEOUT, 3.0)
                    pyExecutor.execute {
                        val result = guarded { started(reply, id).callAttr("check", code, tests, timeout, id).toString() }
                        send(reply, PyProtocol.MSG_RESULT, id) { putString(PyProtocol.KEY_JSON, result) }
                    }
                }
                PyProtocol.MSG_SYNTAX -> {
                    val code = data.getString(PyProtocol.KEY_CODE).orEmpty()
                    pyExecutor.execute {
                        val result = guarded { started(reply, id).callAttr("syntax_check", code).toString() }
                        send(reply, PyProtocol.MSG_RESULT, id) { putString(PyProtocol.KEY_JSON, result) }
                    }
                }
                PyProtocol.MSG_INPUT -> bridges[id]?.offer(
                    if (data.getBoolean(PyProtocol.KEY_EOF)) null else data.getString(PyProtocol.KEY_LINE).orEmpty(),
                )
                PyProtocol.MSG_STOP -> {
                    bridges[id]?.close()
                    stopExecutor.execute { runCatching { mod().callAttr("request_stop", id) } }
                }
            }
        }
    }

    /** Интерпретатор готов, отсчёт времени программы начинается сейчас (первый запуск Python долгий). */
    private fun started(reply: Messenger?, id: String): PyObject {
        val m = mod()
        send(reply, PyProtocol.MSG_STARTED, id)
        return m
    }

    /** Ошибку самого интерпретатора превращаем в JSON-ответ, а не в падение процесса. */
    private inline fun guarded(block: () -> String): String = try {
        block()
    } catch (t: Throwable) {
        PyProtocol.internalErrorJson(t.message ?: t.javaClass.simpleName)
    }

    private fun send(to: Messenger?, what: Int, id: String, fill: Bundle.() -> Unit = {}) {
        if (to == null) return
        val m = Message.obtain(null, what)
        m.data = Bundle().apply { putString(PyProtocol.KEY_ID, id); fill() }
        try {
            to.send(m)
        } catch (_: RemoteException) {
            // Интерфейс закрылся — результат никому не нужен.
        }
    }

    /**
     * Мост между pa_runner и интерфейсом: Python вызывает output() и readLine().
     * readLine() блокирует поток Python, пока пользователь не введёт строку.
     */
    inner class Bridge(private val id: String, private val to: Messenger?) {
        private val queue = LinkedBlockingQueue<Any>()
        @Volatile private var closed = false

        fun output(text: String) = send(to, PyProtocol.MSG_OUTPUT, id) { putString(PyProtocol.KEY_TEXT, text) }

        fun readLine(prompt: String): String? {
            if (closed) return null
            send(to, PyProtocol.MSG_INPUT_REQUEST, id) { putString(PyProtocol.KEY_TEXT, prompt) }
            val v = queue.take()
            return if (v === EOF) null else v as String
        }

        fun offer(line: String?) { queue.offer(line ?: EOF) }

        fun close() {
            closed = true
            queue.offer(EOF)
        }
    }

    private companion object {
        val EOF = Any()
    }
}

/** Протокол обмена сообщениями между приложением и процессом Python. */
object PyProtocol {
    const val MSG_HELLO = 1
    const val MSG_RUN = 2
    const val MSG_CHECK = 3
    const val MSG_SYNTAX = 4
    const val MSG_STOP = 5
    const val MSG_INPUT = 6
    const val MSG_WARM_UP = 7

    const val MSG_PID = 101
    const val MSG_OUTPUT = 102
    const val MSG_INPUT_REQUEST = 103
    const val MSG_RESULT = 104
    const val MSG_STARTED = 105

    const val KEY_ID = "id"
    const val KEY_PID = "pid"
    const val KEY_CODE = "code"
    const val KEY_STDIN = "stdin"
    const val KEY_TIMEOUT = "timeout"
    const val KEY_INTERACTIVE = "interactive"
    const val KEY_TESTS = "tests"
    const val KEY_JSON = "json"
    const val KEY_TEXT = "text"
    const val KEY_LINE = "line"
    const val KEY_EOF = "eof"

    fun internalErrorJson(message: String): String {
        val m = message.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", " ")
        return "{\"internalError\":\"$m\"}"
    }
}
