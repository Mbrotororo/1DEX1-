package com.onedex.twoweeks

import android.app.Application
import android.graphics.Bitmap
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.unit.dp
import androidx.test.core.app.ApplicationProvider
import com.github.takahirom.roborazzi.captureRoboImage
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.time.LocalDate

/** Проходит экраны и складывает снимки в build/shots. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], qualifiers = "w360dp-h740dp-xhdpi")
class ScreensTest {
    @get:Rule val rule = createComposeRule()
    private val app = ApplicationProvider.getApplicationContext<Application>()

    @Before fun freeze() { rule.mainClock.autoAdvance = false }

    /** Нажатие без анимации: с замороженными часами волна от касания не заканчивается. */
    private fun SemanticsNodeInteraction.tap() {
        performSemanticsAction(androidx.compose.ui.semantics.SemanticsActions.OnClick)
        rule.mainClock.advanceTimeByFrame()
    }
    private fun open(state: AppState): AppViewModel {
        Store(app).save(state)
        val vm = AppViewModel(app)
        rule.setContent { AppTheme { App(vm) } }
        rule.mainClock.advanceTimeByFrame()
        return vm
    }
    private fun shot(name: String) {
        rule.mainClock.advanceTimeBy(700)
        rule.onAllNodes(isRoot()).onLast().captureRoboImage("build/shots/$name.png")
    }
    private fun day(n: Int, level: Level = Level.MEDIUM) = AppState(level, n - 1, LocalDate.now().minusDays(1))

    @Test fun welcome() {
        val vm = open(AppState())
        rule.onNodeWithText("Средний").tap()
        shot("welcome")
        rule.onNodeWithText("Начать").tap()
        assert(vm.state.level == Level.MEDIUM)
    }
    @Test fun home() { open(day(6)); shot("home") }
    @Test fun homeDone() { open(AppState(Level.EASY, 6, LocalDate.now(), setOf(6))); shot("home_done") }
    @Test fun homeComplete() { open(AppState(Level.EASY, 14, LocalDate.now().minusDays(1))); shot("home_complete") }
    @Test fun homeBigFont() { org.robolectric.RuntimeEnvironment.setFontScale(1.5f); open(day(12)); shot("home_big") }

    @Test fun workout() {
        val vm = open(day(6))
        rule.onNodeWithText("Начать тренировку").tap()
        repeat(2) { vm.nextStep() }; shot("rest")
        vm.nextStep(); shot("reps")
        repeat(6) { vm.nextStep() }; vm.tick(10_000); shot("hold"); rule.onNodeWithText("0:25").assertExists()
        rule.onNodeWithText("Пауза").tap(); assert(vm.session!!.paused)
        rule.onNodeWithText("Выйти").tap(); shot("leave")
    }
    @Test fun testDay() {
        val vm = open(AppState(Level.EASY))
        vm.startWorkout(); repeat(3) { vm.nextStep() }; shot("test_hold")
        rule.onNodeWithText("Старт").tap(); vm.tick(48_000); shot("test_running"); rule.onNodeWithText("0:43", substring = true).assertExists()
        rule.onNodeWithText("Стоп").tap()
        assert(vm.state.tests[1]!![TestKind.WALL_SIT]!! >= 43)
        repeat(5) { vm.nextStep() }; shot("test_reps")
        rule.onNodeWithText("+5").tap(); rule.mainClock.advanceTimeByFrame()
        rule.onNodeWithText("Записать").tap()
        assert(vm.state.tests[1]!![TestKind.SQUATS] == 5); assert(vm.state.done == 1)
        shot("finished")
    }
    @Test fun results() {
        val t = AppState(Level.EASY, 14, LocalDate.now(), setOf(1, 2, 3), mapOf(
            1 to TestKind.entries.zip(listOf(41, 35, 12, 28)).toMap(), 14 to TestKind.entries.zip(listOf(72, 66, 19, 34)).toMap()))
        open(t).screen = Screen.RESULTS; shot("results")
    }
    @Test fun settings() { open(day(3).copy(reminderMinutes = 1110)).screen = Screen.SETTINGS; shot("settings") }
    @Test fun shower() { open(day(3)).screen = Screen.SHOWER; shot("shower") }
    @Test fun photosEmpty() { open(day(1)).screen = Screen.PHOTOS; shot("photos_empty") }
    @Test fun compare() {
        fun b(c: Long) = Bitmap.createBitmap(300, 400, Bitmap.Config.ARGB_8888).apply { eraseColor(c.toInt()) }
        rule.setContent { AppTheme { Compare(b(0xFF557799), b(0xFF997755)) } }
        shot("compare")
    }
    @Test @Config(qualifiers = "w600dp-h1000dp-xhdpi") fun figures() {
        rule.setContent {
            AppTheme {
                Column { (Exercise.entries + null).chunked(4).forEach { row -> Row { row.forEach { e ->
                    Column(Modifier.width(150.dp)) {
                        Text(e?.name ?: "STAND"); Figure(e, 0f, Modifier.size(110.dp), moving = false)
                        Figure(e, 1f, Modifier.size(110.dp))
                    } } } } }
            }
        }
        rule.mainClock.advanceTimeBy(1300)
        rule.onRoot().captureRoboImage("build/shots/figures.png")
    }
}
