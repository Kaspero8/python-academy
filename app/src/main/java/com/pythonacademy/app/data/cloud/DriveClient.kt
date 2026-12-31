package com.pythonacademy.app.data.cloud

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.IOException
import java.util.concurrent.TimeUnit

/** Ошибка синхронизации с текстом для человека. */
class CloudException(message: String, val kind: Kind = Kind.OTHER) : Exception(message) {
    enum class Kind { OFFLINE, LOGIN, CANCELLED, OTHER }
}

@Serializable
data class DriveFile(val id: String, val version: String)

@Serializable
data class DriveUser(val emailAddress: String = "", val permissionId: String = "")

/** Выдаёт ключ доступа Google и забывает устаревший. */
interface TokenSource {
    suspend fun token(): String
    suspend fun forget(token: String)
}

/**
 * Файл прогресса в скрытой папке приложения на Google Диске (appDataFolder).
 * Обращается к Диску напрямую, своего сервера у приложения нет.
 */
class DriveClient(
    private val tokens: TokenSource,
    private val client: OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .build(),
) {
    private val api = "https://www.googleapis.com/drive/v3"
    private val upload = "https://www.googleapis.com/upload/drive/v3"

    @Serializable private data class FileList(val files: List<DriveFile> = emptyList())
    @Serializable private data class About(val user: DriveUser)

    private val json = Json { ignoreUnknownKeys = true }
    private val jsonType = "application/json; charset=utf-8".toMediaType()

    suspend fun user(): DriveUser =
        json.decodeFromString(About.serializer(), call(Request.Builder().url("$api/about?fields=user(emailAddress,permissionId)"))).user

    suspend fun list(): List<DriveFile> {
        val url = "$api/files".toHttpUrl().newBuilder()
            .addQueryParameter("spaces", "appDataFolder")
            .addQueryParameter("q", "name = '$FILE_NAME' and trashed = false")
            .addQueryParameter("orderBy", "createdTime")
            .addQueryParameter("fields", "files(id,version)")
            .build()
        return json.decodeFromString(FileList.serializer(), call(Request.Builder().url(url))).files
    }

    suspend fun read(file: DriveFile): String = call(Request.Builder().url("$api/files/${file.id}?alt=media"))

    /**
     * Сохраняет документ; лишние файлы (если устройства впервые вошли одновременно) удаляет.
     * false — с момента [seen] файл изменило другое устройство, нужно объединить заново.
     */
    suspend fun write(text: String, seen: List<DriveFile>): Boolean {
        if (list() != seen) return false
        val body = text.toRequestBody(jsonType)
        if (seen.isEmpty()) {
            val meta = """{"name":"$FILE_NAME","parents":["appDataFolder"]}""".toRequestBody(jsonType)
            val parts = MultipartBody.Builder().setType("multipart/related".toMediaType()).addPart(meta).addPart(body).build()
            call(Request.Builder().url("$upload/files?uploadType=multipart").post(parts))
        } else {
            call(Request.Builder().url("$upload/files/${seen.first().id}?uploadType=media").patch(body))
        }
        for (extra in seen.drop(1)) call(Request.Builder().url("$api/files/${extra.id}").delete())
        return true
    }

    private suspend fun call(request: Request.Builder): String = withContext(Dispatchers.IO) {
        var token = tokens.token()
        for (retry in listOf(true, false)) {
            val (code, text) = try {
                client.newCall(request.header("Authorization", "Bearer $token").build()).execute().use { it.code to it.body?.string().orEmpty() }
            } catch (e: IOException) {
                throw CloudException("Нет связи с Google. Проверьте интернет", CloudException.Kind.OFFLINE)
            }
            if (code in 200..299) return@withContext text
            if (code != 401) {
                val reason = Regex("\"message\"\\s*:\\s*\"([^\"]*)\"").find(text)?.groupValues?.get(1) ?: code.toString()
                throw CloudException("Google Диск: $reason")
            }
            // Ключ устарел или отозван: просим у Google новый и пробуем ещё раз.
            tokens.forget(token)
            if (retry) token = tokens.token()
        }
        throw CloudException(RELOGIN, CloudException.Kind.LOGIN)
    }

    companion object {
        const val FILE_NAME = "progress.json"
        const val RELOGIN = "Вход в Google устарел. Войдите ещё раз"
    }
}
