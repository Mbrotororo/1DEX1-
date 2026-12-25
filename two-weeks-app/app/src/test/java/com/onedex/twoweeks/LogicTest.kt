package com.onedex.twoweeks

import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import java.time.LocalDate
import java.time.LocalDateTime

@RunWith(RobolectricTestRunner::class)
class LogicTest {
    private val d1 = LocalDate.of(2027, 1, 1)

    @Test fun `training days last 10 to 20 minutes`() {
        for (l in Level.entries) for (d in 2..13) {
            val sec = durationSeconds(stepsFor(d, l))
            assertTrue("$l day $d: ${sec / 60.0}", sec in 600..1200)
        }
    }

    @Test fun `holds start at 20 to 30 seconds and load never drops`() {
        for (l in Level.entries) {
            for (e in listOf(Exercise.WALL_SIT, Exercise.PLANK)) assertTrue(amountFor(e, 2, l) in 20..30)
            for (e in Exercise.entries) {
                val v = (2..13).filter { dayType(it) != DayType.LIGHT }.map { amountFor(e, it, l) }
                assertEquals(v.sorted(), v)
                assertTrue(v.first() > 0)
            }
        }
    }

    @Test fun `test and light days are where promised`() {
        assertEquals(listOf(1, 14), (1..14).filter { dayType(it) == DayType.TEST })
        assertEquals(listOf(4, 7, 11), (1..14).filter { dayType(it) == DayType.LIGHT })
    }

    @Test fun `shower goes from 15 to 60`() {
        assertEquals(15, showerSeconds(1)); assertEquals(60, showerSeconds(14))
        assertEquals((1..14).map(::showerSeconds).sorted(), (1..14).map(::showerSeconds))
    }

    @Test fun `one program day per calendar day, gaps keep progress`() {
        val a = AppState(level = Level.EASY).finishDay(d1)
        assertEquals(1, a.done)
        assertEquals(a, a.finishDay(d1))
        assertEquals(2, a.finishDay(d1.plusDays(5)).done)
        assertEquals(1, a.showerDay(d1)); assertEquals(2, a.showerDay(d1.plusDays(1)))
    }

    @Test fun `program ends at 14`() {
        var s = AppState()
        repeat(20) { s = s.finishDay(d1.plusDays(it.toLong())) }
        assertEquals(14, s.done); assertTrue(s.complete); assertEquals(14, s.day)
    }

    @Test fun `state survives json`() {
        val s = AppState(Level.HARD, 3, d1, setOf(1, 3), emptyMap(), 4, 7, 1110).withTest(1, TestKind.PLANK, 42)
        assertEquals(s, AppState.fromJson(s.toJson()))
        assertEquals(AppState(), AppState.fromJson(AppState().toJson()))
    }

    @Test fun `session counts down, pauses and advances`() {
        val s = Session(listOf(Step.Rest(10), Step.Work(Exercise.SQUAT, 12), Step.Work(Exercise.PLANK, 20)))
        assertEquals(10, s.remainingSeconds)
        s.paused = true; assertFalse(s.tick(60_000)); assertEquals(10, s.remainingSeconds)
        s.paused = false; s.extendRest(20); assertFalse(s.tick(10_000)); assertEquals(20, s.remainingSeconds)
        assertTrue(s.tick(20_000)); assertEquals(1, s.index)
        assertFalse(s.tick(999_000)); assertEquals(1, s.index)
        s.next(); assertEquals(20, s.remainingSeconds)
        assertTrue(s.tick(20_000)); assertTrue(s.finished); assertFalse(s.tick(1000))
    }

    @Test fun `hold test waits for start and skips lead time`() {
        val s = Session(listOf(Step.Test(TestKind.PLANK)))
        s.tick(9000); assertEquals(0, s.testSeconds); assertEquals(5, s.leadSeconds)
        s.startTest(); s.tick(5000); assertEquals(0, s.testSeconds); s.tick(31_500); assertEquals(31, s.testSeconds)
    }

    @Test fun `reminder picks next moment`() {
        val now = LocalDateTime.of(2027, 1, 31, 18, 30)
        assertEquals(LocalDateTime.of(2027, 1, 31, 19, 0), Reminder.nextTime(now, 19 * 60))
        assertEquals(LocalDateTime.of(2027, 2, 1, 18, 30), Reminder.nextTime(now, 18 * 60 + 30))
    }

    @Test fun plurals() {
        assertEquals(listOf("раз", "раза", "раз", "раз", "раза"), listOf(1, 2, 5, 12, 22).map { plural(it, "раз", "раза", "раз") })
    }
}
