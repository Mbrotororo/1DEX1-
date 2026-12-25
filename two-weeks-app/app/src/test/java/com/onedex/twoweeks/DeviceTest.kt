package com.onedex.twoweeks

import android.app.AlarmManager
import android.app.Application
import android.app.NotificationManager
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Color
import android.net.Uri
import androidx.exifinterface.media.ExifInterface
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config
import java.io.File
import java.time.LocalDate

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class DeviceTest {
    private val app = ApplicationProvider.getApplicationContext<Application>()

    private fun jpeg(w: Int, h: Int, orientation: Int): Uri {
        val f = File(app.cacheDir, "src.jpg")
        val b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888).apply { eraseColor(Color.RED) }
        f.outputStream().use { b.compress(Bitmap.CompressFormat.JPEG, 90, it) }
        ExifInterface(f).apply { setAttribute(ExifInterface.TAG_ORIENTATION, "$orientation"); saveAttributes() }
        return Uri.fromFile(f)
    }

    @Test fun `rotated large photo is upright and small`() {
        val store = PhotoStore(app)
        assertTrue(store.import(Slot.BEFORE, jpeg(4000, 3000, ExifInterface.ORIENTATION_ROTATE_90)))
        val b = store.load(Slot.BEFORE)!!
        assertEquals(1200 to 1600, b.width to b.height)
    }

    @Test fun `broken file is refused and old photo stays`() {
        val store = PhotoStore(app)
        assertTrue(store.import(Slot.AFTER, jpeg(300, 400, ExifInterface.ORIENTATION_NORMAL)))
        val bad = File(app.cacheDir, "bad.jpg").apply { writeText("not a picture") }
        assertFalse(store.import(Slot.AFTER, Uri.fromFile(bad)))
        assertFalse(store.import(Slot.AFTER, Uri.parse("content://nobody/1")))
        assertEquals(300, store.load(Slot.AFTER)!!.width)
        store.delete(Slot.AFTER); assertNull(store.load(Slot.AFTER))
    }

    private fun fire(state: AppState, action: String? = null): Pair<Int, Int> {
        Store(app).save(state)
        ReminderReceiver().onReceive(app, Intent(action))
        val shown = shadowOf(app.getSystemService(NotificationManager::class.java)).size()
        return shown to shadowOf(app.getSystemService(AlarmManager::class.java)).scheduledAlarms.size
    }

    @Test fun `reminder shows and reschedules`() {
        shadowOf(app).grantPermissions(android.Manifest.permission.POST_NOTIFICATIONS)
        assertEquals(1 to 1, fire(AppState(Level.EASY, reminderMinutes = 1100)))
    }

    @Test fun `reminder is silent when done, off, complete or after reboot`() {
        shadowOf(app).grantPermissions(android.Manifest.permission.POST_NOTIFICATIONS)
        assertEquals(0 to 1, fire(AppState(Level.EASY, 1, LocalDate.now(), reminderMinutes = 1100)))
        assertEquals(0 to 1, fire(AppState(Level.EASY, reminderMinutes = 1100), Intent.ACTION_BOOT_COMPLETED))
        assertEquals(0 to 0, fire(AppState(Level.EASY, 14, reminderMinutes = 1100)))
        assertEquals(0 to 0, fire(AppState(Level.EASY)))
    }

    @Test fun `whole program runs and an interrupted day resumes`() {
        Store(app).save(AppState(Level.EASY, 1, LocalDate.now().minusDays(1)))
        val vm = AppViewModel(app)
        vm.startWorkout(); repeat(5) { vm.nextStep() }
        val again = AppViewModel(app)
        assertTrue(again.canResume)
        again.startWorkout(); assertEquals(5, again.session!!.index)
        while (again.session != null) again.nextStep()
        assertEquals(Screen.FINISHED, again.screen); assertEquals(2, again.state.done)
        again.startWorkout(); assertNull(again.session)
        assertFalse(AppViewModel(app).canResume)
    }

    @Test fun `corrupt saved state falls back to a fresh one`() {
        app.getSharedPreferences("two_weeks", 0).edit().putString("state", "{oops").commit()
        assertEquals(AppState(), Store(app).load())
    }
}
