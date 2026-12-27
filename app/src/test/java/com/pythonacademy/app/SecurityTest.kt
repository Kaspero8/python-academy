package com.pythonacademy.app

import com.pythonacademy.app.data.content.CourseIndex
import com.pythonacademy.app.data.content.CourseUpdater
import com.pythonacademy.app.data.content.LevelRef
import com.pythonacademy.app.ui.components.ExternalLinks
import kotlinx.coroutines.test.runTest
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Protocol
import okhttp3.Response
import okhttp3.ResponseBody.Companion.toResponseBody
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File

/** Защита от подменённого обновления курса и опасных ссылок. */
class SecurityTest {
    @get:Rule val tmp = TemporaryFolder()

    @Test fun courseFileNames() {
        assertTrue(CourseUpdater.isSafeFileName("level1.json"))
        assertTrue(CourseUpdater.isSafeFileName("level_10-extra.json"))
        listOf(
            "../level1.json", "..\\level1.json", "a/level1.json", "/data/x.json", "level1.json.bak",
            "index.json", ".json", "level1", "level 1.json", "%2e%2e%2fx.json", "",
        ).forEach { assertFalse(it, CourseUpdater.isSafeFileName(it)) }
    }

    @Test fun externalLinks() {
        assertTrue(ExternalLinks.isSafe("https://docs.python.org/3/library/functions.html"))
        assertTrue(ExternalLinks.isSafe("https://git-scm.com/book/ru/v2"))
        assertTrue(ExternalLinks.isSafe("https://example.org"))
        listOf(
            "http://docs.python.org/", "intent://scan#Intent;scheme=x;end", "javascript:alert(1)",
            "file:///data/data/com.pythonacademy.app/databases/python_academy.db",
            "content://com.example/x", "https://", "https://exa mple.org", "HTTPS//x",
        ).forEach { assertFalse(it, ExternalLinks.isSafe(it)) }
    }

    /** index.json с путём «../» не должен приводить к записи файлов вне папки обновления. */
    @Test fun courseUpdateRejectsPathTraversal() = runTest {
        val filesDir = tmp.newFolder("files")
        val index = """{"version": 999, "format": 1, "levels": [{"id": 1, "title": "x", "file": "../../evil.json", "lessons": 1}]}"""
        val client = OkHttpClient.Builder().addInterceptor { chain ->
            val body = if (chain.request().url.encodedPath.endsWith("index.json")) index else "{}"
            Response.Builder().request(chain.request()).protocol(Protocol.HTTP_1_1).code(200).message("OK")
                .body(body.toResponseBody("application/json".toMediaType())).build()
        }.build()
        val updater = CourseUpdater(filesDir, client, "https://example.org/course/")
        val result = updater.check(CourseIndex(version = 1, levels = listOf(LevelRef(1, "x", "level1.json", 1))))
        assertFalse(result.downloaded)
        assertNotNull(result.error)
        assertFalse(File(tmp.root, "evil.json").exists())
        assertFalse(File(filesDir.parentFile, "evil.json").exists())
        assertEquals(null, updater.readIndex(updater.updateDir))
    }
}
