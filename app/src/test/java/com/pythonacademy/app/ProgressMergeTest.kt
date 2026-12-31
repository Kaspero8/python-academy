package com.pythonacademy.app

import com.pythonacademy.app.data.cloud.ProgressDoc
import com.pythonacademy.app.data.cloud.ProgressMerge
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Те же примеры проходит версия для компьютера (desktop/test/sync.test.mjs). */
class ProgressMergeTest {
    @Test fun sharedFixtures() {
        // Тесты Gradle запускает из папки модуля app.
        val cases = Json.parseToJsonElement(File("../tools/sync-fixtures/merge.json").readText()).jsonArray
        assertTrue(cases.size >= 16)
        for (case in cases) {
            val c = case.jsonObject
            fun doc(key: String) = c.getValue(key).takeIf { it != JsonNull }?.let { ProgressDoc.parse(it.toString()) }
            val name = c.getValue("name").jsonPrimitive.content
            val got = ProgressMerge.merge(doc("base"), doc("local")!!, doc("remote")!!)
            assertEquals(name, doc("expected"), got)
            assertEquals("$name (повторно)", got, ProgressMerge.merge(got, got, got))
            assertEquals("$name (через JSON)", got, ProgressDoc.parse(got.toJson()))
        }
    }

    @Test fun foreignOrNewerFileIsRejected() {
        assertThrows(IllegalStateException::class.java) { ProgressDoc.parse("{oops") }
        assertThrows(IllegalStateException::class.java) { ProgressDoc.parse("""{"format":"other"}""") }
        val e = assertThrows(IllegalStateException::class.java) { ProgressDoc.parse("""{"format":"python-academy-sync","v":2,"lessons":[]}""") }
        assertTrue(e.message!!.contains("Обновите"))
    }
}
