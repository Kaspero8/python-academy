package com.pythonacademy.app.work

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.pythonacademy.app.MainActivity
import com.pythonacademy.app.R

object Notifications {
    const val CHANNEL_REMINDERS = "reminders"
    private const val ID_REMINDER = 1001

    fun createChannels(context: Context) {
        val nm = context.getSystemService(NotificationManager::class.java)
        val ch = NotificationChannel(CHANNEL_REMINDERS, "Напоминания о занятиях", NotificationManager.IMPORTANCE_DEFAULT).apply {
            description = "Ежедневное напоминание, чтобы не прервать серию"
        }
        nm.createNotificationChannel(ch)
    }

    fun canNotify(context: Context): Boolean =
        (Build.VERSION.SDK_INT < 33 || ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED) &&
            NotificationManagerCompat.from(context).areNotificationsEnabled()

    fun showReminder(context: Context, title: String, text: String, emojiRes: Int = R.drawable.emoji_fire) {
        if (!canNotify(context)) return
        val intent = Intent(Intent.ACTION_VIEW, Uri.parse("pythonacademy://continue"), context, MainActivity::class.java)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
        val pi = PendingIntent.getActivity(context, 0, intent, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val n = NotificationCompat.Builder(context, CHANNEL_REMINDERS)
            .setSmallIcon(R.drawable.ic_notification)
            // Эмодзи Fluent 3D картинкой: в тексте уведомления был бы системный шрифт эмодзи.
            .setLargeIcon(android.graphics.BitmapFactory.decodeResource(context.resources, emojiRes))
            .setContentTitle(title)
            .setContentText(text)
            .setStyle(NotificationCompat.BigTextStyle().bigText(text))
            .setContentIntent(pi)
            .setAutoCancel(true)
            .build()
        try {
            NotificationManagerCompat.from(context).notify(ID_REMINDER, n)
        } catch (_: SecurityException) {
        }
    }
}
