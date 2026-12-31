package com.pythonacademy.app

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import com.pythonacademy.app.data.cloud.CloudSync
import com.pythonacademy.app.data.cloud.DriveClient
import com.pythonacademy.app.data.cloud.GoogleAuth
import com.pythonacademy.app.data.cloud.ProgressDoc
import com.pythonacademy.app.data.cloud.ProgressStore
import com.pythonacademy.app.data.cloud.TokenSource
import com.pythonacademy.app.data.content.ContentRepository
import com.pythonacademy.app.data.db.AppDatabase
import com.pythonacademy.app.data.db.MetaEntity
import com.pythonacademy.app.data.db.SavedProgramEntity
import com.pythonacademy.app.data.settings.SettingsRepository
import com.pythonacademy.app.domain.ClockSnapshot
import com.pythonacademy.app.domain.ClockStore
import com.pythonacademy.app.domain.ProgressRepository
import com.pythonacademy.app.domain.TrustedClock
import kotlinx.coroutines.runBlocking
import okhttp3.OkHttpClient
import okhttp3.Protocol
import okhttp3.Response
import okhttp3.ResponseBody.Companion.toResponseBody
import okio.Buffer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.io.File
import java.io.IOException
import java.time.ZoneOffset

/** Два «телефона» с разными базами и один поддельный Google Диск. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], application = android.app.Application::class)
class CloudSyncTest {
    private class RemoteFile(val id: String, var version: Int, var text: String)

    private val files = mutableListOf<RemoteFile>()
    private var offline = false
    private val phones = mutableListOf<Phone>()
    private var now = 20_000 * 86_400_000L

    inner class Phone(name: String) {
        private val ctx = ApplicationProvider.getApplicationContext<Context>()
        val db = Room.inMemoryDatabaseBuilder(ctx, AppDatabase::class.java).allowMainThreadQueries().build()
        val content = ContentRepository(ctx)
        val repo = ProgressRepository(
            db, content,
            TrustedClock(object : ClockStore {
                override suspend fun read(): ClockSnapshot? = null
                override suspend fun write(s: ClockSnapshot) = Unit
            }, { ++now }, { 0L }, { "boot" }, { ZoneOffset.UTC }),
        )
        private val tokens = object : TokenSource {
            override suspend fun token() = "a"
            override suspend fun forget(token: String) = Unit
        }
        val cloud = CloudSync(
            db, SettingsRepository(ctx), repo, GoogleAuth(ctx), File(ctx.filesDir, name).apply { mkdirs() },
            DriveClient(tokens, google),
        )

        init {
            runBlocking { db.meta().put(MetaEntity(ProgressStore.KEY_EMAIL, "me@example.com")) }
            phones += this
        }

        suspend fun solve(index: Int) = repo.recordAttempt(content.course().lessons.first().tasks[index].id, "x$index", true, null)
        suspend fun solved() = db.tasks().solvedCount()
        suspend fun sync() {
            cloud.sync()
            assertEquals(null, cloud.state.value.error)
        }
    }

    private val google = OkHttpClient.Builder().addInterceptor { chain ->
        val r = chain.request()
        if (offline) throw IOException("offline")
        val body = r.body?.let { b -> Buffer().also(b::writeTo).readUtf8() }.orEmpty()
        val file = files.find { it.id == r.url.pathSegments.last() }
        var code = 200
        var answer = "{}"
        when {
            r.header("Authorization") != "Bearer a" -> code = 401
            r.method == "GET" && file == null ->
                answer = files.joinToString(",", """{"files":[""", "]}") { """{"id":"${it.id}","version":"${it.version}"}""" }
            r.method == "GET" -> answer = file!!.text
            r.method == "DELETE" -> files.remove(file)
            file != null -> { file.text = body; file.version++ }
            else -> {
                assertTrue(body.contains(""""parents":["appDataFolder"]"""))
                files += RemoteFile("f${files.size}", 1, "{\"format\"" + body.substringAfter("{\"format\"").substringBeforeLast("\r\n--"))
            }
        }
        Response.Builder().request(r).protocol(Protocol.HTTP_1_1).code(code).message("").body(answer.toResponseBody()).build()
    }.build()

    @After fun tearDown() = phones.forEach { it.db.close() }

    @Test fun progressIsSharedAndDeletionsSpread() = runBlocking {
        val a = Phone("a")
        val b = Phone("b")
        a.solve(0)
        val quizLesson = a.content.course().lessons.first()
        a.repo.submitQuiz(quizLesson, 5, 5, """["0","1"]""")
        a.db.programs().insert(SavedProgramEntity(title = "Моя", code = "print(1)", createdAt = 5, updatedAt = 6))
        b.solve(1)
        a.sync(); b.sync(); a.sync()
        for (p in listOf(a, b)) {
            assertEquals(2, p.solved())
            assertTrue(p.db.lessons().get(quizLesson.id)!!.completed)
            assertEquals("Моя", p.db.programs().all().single().title)
            assertEquals("""["0","1"]""", p.db.quizzes().all().single().answersJson)
        }
        assertEquals(a.repo.snapshot().totalXp, b.repo.snapshot().totalXp)

        b.db.programs().clear()
        b.sync(); a.sync()
        assertEquals(0, a.db.programs().count())

        val version = files.single().version
        a.sync(); b.sync()
        assertEquals("без изменений файл не перезаписывается", version, files.single().version)
    }

    @Test fun twoFilesAreJoined() = runBlocking {
        val a = Phone("c")
        val b = Phone("d")
        a.solve(0)
        a.sync()
        val first = files.removeAt(0)
        b.solve(1)
        b.sync()
        files += RemoteFile("extra", 1, first.text)
        b.sync()
        assertEquals(1, files.size)
        assertEquals(2, b.solved())
    }

    @Test fun offlineAndBrokenFileKeepLocalProgress() = runBlocking {
        val a = Phone("e")
        a.solve(0)
        files += RemoteFile("bad", 1, "{oops")
        assertTrue(a.cloud.sync())
        assertTrue(a.cloud.state.value.error!!.contains("повреждён"))
        assertEquals("{oops", files.single().text)
        offline = true
        assertFalse(a.cloud.sync())
        assertTrue(a.cloud.state.value.error!!.contains("Нет связи"))
        assertEquals(1, a.solved())
    }

    @Test fun resetOnComputerClearsPhone() = runBlocking {
        val a = Phone("g")
        a.solve(0)
        a.sync()
        files.single().apply { text = ProgressDoc(resetAt = now + 1).toJson(); version++ }
        a.sync()
        assertEquals(0, a.solved())
        assertEquals(0, a.repo.snapshot().totalXp)
    }
}
