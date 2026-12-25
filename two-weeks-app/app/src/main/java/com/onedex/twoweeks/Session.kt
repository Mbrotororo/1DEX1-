package com.onedex.twoweeks

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

/** Ход тренировки без таймеров внутри: время приходит снаружи через [tick]. */
class Session(val steps: List<Step>, start: Int = 0) {
    var index by mutableIntStateOf(start)
        private set
    var elapsedMs by mutableLongStateOf(0L)
        private set
    var paused by mutableStateOf(false)
    /** Тест на удержание запускается кнопкой. */
    var started by mutableStateOf(false)
        private set
    private var extraMs by mutableLongStateOf(0L)

    val step: Step? get() = steps.getOrNull(index)
    val finished get() = index >= steps.size
    val nextWork: Step? get() = steps.drop(index + 1).firstOrNull { it !is Step.Rest }

    private val limitMs: Long?
        get() = when (val s = step) {
            is Step.Rest -> s.seconds * 1000L + extraMs
            is Step.Work -> if (s.exercise.timed) s.amount * 1000L else null
            else -> null
        }

    val remainingSeconds: Int
        get() = limitMs?.let { ((it - elapsedMs).coerceAtLeast(0) + 999) / 1000 }?.toInt() ?: 0

    /** Секунды теста: первые [LEAD_MS] даются, чтобы встать в позицию. */
    val testSeconds: Int get() = ((elapsedMs - LEAD_MS).coerceAtLeast(0) / 1000).toInt()
    val leadSeconds: Int get() = ((LEAD_MS - elapsedMs).coerceAtLeast(0) + 999).toInt() / 1000

    /** Возвращает true, если шаг закончился сам. */
    fun tick(ms: Long): Boolean {
        if (paused || finished) return false
        if (step is Step.Test && !started) return false
        elapsedMs += ms
        val limit = limitMs ?: return false
        if (elapsedMs < limit) return false
        next()
        return true
    }

    fun startTest() { started = true }

    fun extendRest(seconds: Int) { if (step is Step.Rest) extraMs += seconds * 1000L }

    fun next() {
        if (!finished) index++
        elapsedMs = 0
        extraMs = 0
        started = false
        paused = false
    }

    companion object { const val LEAD_MS = 5000L }
}
