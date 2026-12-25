package com.onedex.twoweeks

import android.Manifest
import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.ZoneId

object Reminder {
    private const val CHANNEL = "daily"

    fun nextTime(now: LocalDateTime, minutes: Int): LocalDateTime {
        val today = now.toLocalDate().atTime(minutes / 60, minutes % 60)
        return if (today.isAfter(now)) today else today.plusDays(1)
    }

    fun schedule(context: Context, state: AppState) {
        val alarms = context.getSystemService(AlarmManager::class.java)
        val pi = PendingIntent.getBroadcast(
            context, 1, Intent(context, ReminderReceiver::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        val minutes = state.reminderMinutes
        if (minutes == null || state.complete) return alarms.cancel(pi)
        val at = nextTime(LocalDateTime.now(), minutes).atZone(ZoneId.systemDefault()).toInstant().toEpochMilli()
        alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)
    }

    fun show(context: Context, state: AppState) {
        if (Build.VERSION.SDK_INT >= 33 &&
            context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        ) return
        val nm = context.getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL, "Напоминание о тренировке", NotificationManager.IMPORTANCE_DEFAULT)
        )
        val open = PendingIntent.getActivity(
            context, 2, Intent(context, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE,
        )
        val level = state.level ?: Level.EASY
        nm.notify(
            1,
            Notification.Builder(context, CHANNEL)
                .setSmallIcon(R.drawable.ic_notify)
                .setContentTitle("День ${state.day} из $DAYS")
                .setContentText("${dayType(state.day).title}, примерно ${minutesFor(state.day, level)} мин")
                .setContentIntent(open)
                .setAutoCancel(true)
                .build(),
        )
    }
}

/** Срабатывает по будильнику, а после перезагрузки, обновления или смены времени ставит его заново. */
class ReminderReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val state = Store(context).load()
        if (intent.action == null && state.reminderMinutes != null && state.canTrain(LocalDate.now())) {
            Reminder.show(context, state)
        }
        Reminder.schedule(context, state)
    }
}
