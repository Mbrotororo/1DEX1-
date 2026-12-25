package com.onedex.twoweeks

import android.app.Application
import android.graphics.Bitmap
import android.net.Uri
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.time.LocalDate

enum class Screen { HOME, WORKOUT, FINISHED, SHOWER, PHOTOS, RESULTS, SETTINGS }

class AppViewModel(app: Application) : AndroidViewModel(app) {
    private val store = Store(app)
    private val photoStore = PhotoStore(app)

    var state by mutableStateOf(store.load()); private set
    var screen by mutableStateOf(Screen.HOME)
    var today: LocalDate by mutableStateOf(LocalDate.now()); private set
    var session: Session? = null; private set
    var photos by mutableStateOf<Map<Slot, Bitmap>>(emptyMap()); private set
    var photoError by mutableStateOf(false); private set

    init {
        viewModelScope.launch {
            photos = withContext(Dispatchers.IO) {
                Slot.entries.mapNotNull { s -> photoStore.load(s)?.let { s to it } }.toMap()
            }
        }
    }

    private fun update(s: AppState) { state = s; store.save(s) }

    fun refreshToday() { today = LocalDate.now() }

    fun setLevel(level: Level) {
        // Шаги зависят от уровня, поэтому незаконченная тренировка начнётся заново.
        update(state.copy(level = level, resumeDay = 0, resumeStep = 0))
        session = null
    }

    fun setReminder(minutes: Int?) {
        update(state.copy(reminderMinutes = minutes))
        Reminder.schedule(getApplication(), state)
    }

    val canResume get() = state.resumeDay == state.day && state.resumeStep > 0

    fun startWorkout() {
        refreshToday()
        if (!state.canTrain(today)) return
        session = Session(stepsFor(state.day, state.level ?: Level.EASY), if (canResume) state.resumeStep else 0)
        screen = Screen.WORKOUT
    }

    /** true, если шаг закончился по таймеру. */
    fun tick(ms: Long): Boolean {
        val ended = session?.tick(ms) ?: false
        if (ended) onStepChanged()
        return ended
    }

    fun nextStep() { session?.next(); onStepChanged() }

    fun saveTest(kind: TestKind, value: Int) {
        update(state.withTest(state.day, kind, value))
        nextStep()
    }

    private fun onStepChanged() {
        val s = session ?: return
        if (!s.finished) return update(state.copy(resumeDay = state.day, resumeStep = s.index))
        refreshToday()
        update(state.finishDay(today))
        Reminder.schedule(getApplication(), state)
        session = null
        screen = Screen.FINISHED
    }

    fun leaveWorkout() { session = null; screen = Screen.HOME }

    fun finishShower() {
        update(state.copy(showers = state.showers + state.showerDay(today)))
        screen = Screen.HOME
    }

    fun restart() {
        update(state.restart())
        Reminder.schedule(getApplication(), state)
        session = null
        screen = Screen.HOME
    }

    fun importPhoto(slot: Slot, uri: Uri) {
        viewModelScope.launch {
            val bmp = withContext(Dispatchers.IO) { if (photoStore.import(slot, uri)) photoStore.load(slot) else null }
            photoError = bmp == null
            if (bmp != null) photos = photos + (slot to bmp)
        }
    }

    fun deletePhoto(slot: Slot) { photoStore.delete(slot); photos = photos - slot }
}
