package com.onedex.twoweeks

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.time.LocalDate

data class AppState(
    val level: Level? = null,
    val done: Int = 0,
    val lastDone: LocalDate? = null,
    val showers: Set<Int> = emptySet(),
    /** Ключ: день (1 или 14), значение: результат по виду теста. */
    val tests: Map<Int, Map<TestKind, Int>> = emptyMap(),
    val resumeDay: Int = 0,
    val resumeStep: Int = 0,
    val reminderMinutes: Int? = null,
) {
    val complete get() = done >= DAYS
    val day get() = (done + 1).coerceAtMost(DAYS)
    fun doneToday(today: LocalDate) = lastDone == today
    fun canTrain(today: LocalDate) = !complete && !doneToday(today)
    /** День, к которому относится душ: сегодняшний, даже если тренировка уже закрыта. */
    fun showerDay(today: LocalDate) = if (doneToday(today)) done else day

    fun finishDay(today: LocalDate) =
        if (!canTrain(today)) this
        else copy(done = done + 1, lastDone = today, resumeDay = 0, resumeStep = 0)

    fun withTest(day: Int, kind: TestKind, value: Int) =
        copy(tests = tests + (day to (tests[day].orEmpty() + (kind to value))))

    /** Прогресс стирается, уровень и напоминание остаются на выбор. */
    fun restart() = AppState(reminderMinutes = reminderMinutes)

    fun toJson(): String = JSONObject().apply {
        put("level", level?.name ?: JSONObject.NULL)
        put("done", done)
        put("lastDone", lastDone?.toString() ?: JSONObject.NULL)
        put("showers", JSONArray(showers.toList()))
        put("tests", JSONObject().apply {
            tests.forEach { (d, r) ->
                put("$d", JSONObject().apply { r.forEach { (k, v) -> put(k.name, v) } })
            }
        })
        put("resumeDay", resumeDay)
        put("resumeStep", resumeStep)
        put("reminder", reminderMinutes ?: JSONObject.NULL)
    }.toString()

    companion object {
        fun fromJson(text: String): AppState = JSONObject(text).run {
            fun str(k: String) = if (isNull(k)) null else getString(k)
            val showerArr = getJSONArray("showers")
            val testObj = getJSONObject("tests")
            AppState(
                level = str("level")?.let(Level::valueOf),
                done = getInt("done"),
                lastDone = str("lastDone")?.let(LocalDate::parse),
                showers = (0 until showerArr.length()).map(showerArr::getInt).toSet(),
                tests = testObj.keys().asSequence().associate { d ->
                    val r = testObj.getJSONObject(d)
                    d.toInt() to r.keys().asSequence().associate { TestKind.valueOf(it) to r.getInt(it) }
                },
                resumeDay = getInt("resumeDay"),
                resumeStep = getInt("resumeStep"),
                reminderMinutes = if (isNull("reminder")) null else getInt("reminder"),
            )
        }
    }
}

class Store(context: Context) {
    private val prefs = context.getSharedPreferences("two_weeks", Context.MODE_PRIVATE)
    fun load(): AppState = prefs.getString("state", null)
        ?.let { runCatching { AppState.fromJson(it) }.getOrNull() } ?: AppState()
    fun save(state: AppState) = prefs.edit().putString("state", state.toJson()).apply()
}
