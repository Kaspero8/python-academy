package com.pythonacademy.app.ui.components

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri

/**
 * Внешние ссылки (источники уроков, документация) открываются только по https.
 * Ссылки уроков могут прийти с обновлением курса из сети, поэтому схемы вроде
 * intent:, file:, content: или javascript: не передаются системе.
 */
object ExternalLinks {
    private val SAFE = Regex("^https://[A-Za-z0-9.-]+(?::\\d+)?(?:[/?#]\\S*)?$")

    fun isSafe(url: String): Boolean = url.length <= 2048 && SAFE.matches(url.trim())

    fun open(context: Context, url: String) {
        if (!isSafe(url)) return
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url.trim()))
            .addCategory(Intent.CATEGORY_BROWSABLE)
        try {
            context.startActivity(intent)
        } catch (_: ActivityNotFoundException) {
            // Нет браузера — просто ничего не делаем.
        }
    }
}
