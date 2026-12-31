package com.pythonacademy.app.data.cloud

import android.accounts.Account
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import com.google.android.gms.auth.api.identity.AuthorizationRequest
import com.google.android.gms.auth.api.identity.AuthorizationResult
import com.google.android.gms.auth.api.identity.ClearTokenRequest
import com.google.android.gms.auth.api.identity.Identity
import com.google.android.gms.common.api.ApiException
import com.google.android.gms.common.api.CommonStatusCodes
import com.google.android.gms.common.api.Scope
import com.google.android.gms.tasks.Task
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException

/**
 * Доступ к скрытой папке приложения на Google Диске через сервисы Google на телефоне.
 *
 * Ключей в приложении нет: Google узнаёт его по имени пакета и отпечатку подписи (SHA-1),
 * которые указаны в Google Cloud (docs/google-sync-setup.md). Поэтому вход работает только
 * в сборке, подписанной тем же ключом.
 */
class GoogleAuth(private val context: Context) {
    /** Ключ доступа уже есть или нужно показать окно Google. */
    sealed interface Step {
        data class Token(val value: String) : Step
        data class Ask(val intent: PendingIntent) : Step
    }

    /** @param email null — человек выбирает аккаунт, иначе берётся уже выбранный. */
    suspend fun authorize(email: String?): Step {
        val request = AuthorizationRequest.builder().setRequestedScopes(listOf(Scope(APP_DATA)))
        if (email == null) request.setPrompt(AuthorizationRequest.Prompt.SELECT_ACCOUNT) else request.setAccount(Account(email, "com.google"))
        val result = guard { Identity.getAuthorizationClient(context).authorize(request.build()).await() }
        val intent = result.pendingIntent
        return if (result.hasResolution() && intent != null) Step.Ask(intent) else Step.Token(tokenOf(result))
    }

    /** Ответ окна Google. */
    suspend fun finish(data: Intent?): String =
        tokenOf(guard { Identity.getAuthorizationClient(context).getAuthorizationResultFromIntent(data) })

    suspend fun forget(token: String) {
        runCatching { Identity.getAuthorizationClient(context).clearToken(ClearTokenRequest.builder().setToken(token).build()).await() }
    }

    private fun tokenOf(r: AuthorizationResult): String {
        // На странице Google доступ можно не отметить галочкой — тогда сохранять прогресс некуда.
        if (APP_DATA !in r.grantedScopes) throw CloudException("Нет доступа к данным приложения на Диске. Войдите ещё раз и разрешите доступ")
        return r.accessToken ?: throw CloudException(DriveClient.RELOGIN, CloudException.Kind.LOGIN)
    }

    private suspend fun <T> guard(block: suspend () -> T): T = try {
        block()
    } catch (e: ApiException) {
        throw when (e.statusCode) {
            CommonStatusCodes.CANCELED -> CloudException("Вход отменён", CloudException.Kind.CANCELLED)
            CommonStatusCodes.NETWORK_ERROR, CommonStatusCodes.TIMEOUT -> CloudException("Нет связи с Google. Проверьте интернет", CloudException.Kind.OFFLINE)
            CommonStatusCodes.API_NOT_CONNECTED, CommonStatusCodes.SERVICE_DISABLED, CommonStatusCodes.SERVICE_VERSION_UPDATE_REQUIRED ->
                CloudException("На телефоне нет или устарели сервисы Google Play, без них вход не работает")
            CommonStatusCodes.DEVELOPER_ERROR -> CloudException("Эта сборка приложения не зарегистрирована в Google")
            CommonStatusCodes.SIGN_IN_REQUIRED, CommonStatusCodes.INVALID_ACCOUNT -> CloudException(DriveClient.RELOGIN, CloudException.Kind.LOGIN)
            else -> CloudException("Google не принял вход (код ${e.statusCode})")
        }
    }

    private suspend fun <T> Task<T>.await(): T = suspendCancellableCoroutine { c ->
        addOnSuccessListener { c.resume(it) }
        addOnFailureListener { c.resumeWithException(it) }
        addOnCanceledListener { c.cancel() }
    }

    companion object {
        const val APP_DATA = "https://www.googleapis.com/auth/drive.appdata"
    }
}
