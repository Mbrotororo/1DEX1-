package com.onedex.twoweeks

import kotlin.math.roundToInt

const val DAYS = 14

enum class Level(val title: String, val hint: String, val hold: Double, val reps: Double, val rest: Int) {
    EASY("Лёгкий", "Давно не тренировался", 0.7, 0.7, 35),
    MEDIUM("Средний", "Отжимаюсь 10+ раз", 0.85, 1.0, 30),
    HARD("Сложный", "Тренируюсь постоянно", 1.0, 1.2, 20),
}

/** [base] это секунды для удержаний и повторы для остальных. */
enum class Exercise(val title: String, val cue: String, val timed: Boolean, val base: Int) {
    MARCH("Шаг на месте", "Колени выше, руки работают", true, 40),
    JACK("Прыжки «звёздочка»", "Мягко приземляйся на носки", true, 30),
    SQUAT("Приседания", "Пятки на полу, спина прямая", false, 14),
    LUNGE("Выпады", "Чередуй ноги, считай каждый шаг", false, 14),
    WALL_SIT("Стульчик у стены", "Колени под прямым углом", true, 30),
    DEEP_SQUAT("Глубокий присед", "Сиди внизу и дыши спокойно", true, 30),
    PUSHUP("Отжимания", "Тело прямое, как доска", false, 9),
    KNEE_PUSHUP("Отжимания с колен", "Не прогибай поясницу", false, 10),
    PLANK("Планка", "Локти под плечами, живот напряжён", true, 30),
    SIDE_PLANK_L("Боковая планка, левая", "Таз не опускай", true, 15),
    SIDE_PLANK_R("Боковая планка, правая", "Таз не опускай", true, 15),
    LEG_RAISE("Подъёмы ног лёжа", "Поясницу прижми к полу", false, 10),
    BRIDGE("Ягодичный мостик", "Вверху задержись на секунду", false, 12),
    FOLD("Наклон вниз", "Плавно, без рывков", true, 45),
    CHILD("Поза ребёнка", "Тянись руками вперёд", true, 60),
}

enum class DayType(val title: String) {
    TEST("Тест"), LEGS("Ноги"), CORE("Пресс и грудь"), FULL("Всё тело"), LIGHT("Лёгкий день")
}

enum class TestKind(val title: String, val exercise: Exercise, val hold: Boolean, val hint: String) {
    WALL_SIT("Стульчик", Exercise.WALL_SIT, true, "Сиди, сколько сможешь"),
    PLANK("Планка", Exercise.PLANK, true, "Стой, пока держишь спину ровно"),
    PUSHUPS("Отжимания", Exercise.PUSHUP, false, "Сколько раз без остановки"),
    SQUATS("Приседания за минуту", Exercise.SQUAT, false, "Сколько раз за 60 секунд"),
}

sealed interface Step {
    data class Work(val exercise: Exercise, val amount: Int, val set: Int = 1, val sets: Int = 1) : Step
    data class Rest(val seconds: Int) : Step
    data class Test(val kind: TestKind) : Step
}

fun dayType(day: Int): DayType = when (day) {
    1, 14 -> DayType.TEST
    4, 7, 11 -> DayType.LIGHT
    2, 6, 10 -> DayType.LEGS
    3, 8, 12 -> DayType.CORE
    else -> DayType.FULL
}

fun exercisesFor(day: Int, level: Level): List<Exercise> {
    val push = if (level == Level.EASY) Exercise.KNEE_PUSHUP else Exercise.PUSHUP
    return when (dayType(day)) {
        DayType.TEST -> emptyList()
        DayType.LEGS -> listOf(Exercise.SQUAT, Exercise.WALL_SIT, Exercise.LUNGE, Exercise.BRIDGE)
        DayType.CORE -> listOf(push, Exercise.PLANK, Exercise.LEG_RAISE, Exercise.SIDE_PLANK_L, Exercise.SIDE_PLANK_R)
        DayType.FULL -> listOf(Exercise.SQUAT, push, Exercise.WALL_SIT, Exercise.PLANK)
        DayType.LIGHT -> listOf(Exercise.DEEP_SQUAT, Exercise.BRIDGE, Exercise.FOLD, Exercise.CHILD)
    }
}

fun amountFor(ex: Exercise, day: Int, level: Level): Int {
    // В лёгкие дни нагрузка не растёт.
    val passed = if (dayType(day) == DayType.LIGHT) 0 else (day - 2).coerceAtLeast(0)
    return if (ex.timed) {
        ((ex.base * level.hold * (1 + passed * 0.08)) / 5).roundToInt() * 5
    } else {
        // Чётное число, чтобы выпады делились на обе ноги.
        (ex.base * level.reps * (1 + passed * 0.05) / 2).roundToInt() * 2
    }
}

fun stepsFor(day: Int, level: Level): List<Step> = buildList {
    add(Step.Work(Exercise.MARCH, 60))
    add(Step.Work(Exercise.JACK, 30))
    if (dayType(day) == DayType.TEST) {
        TestKind.entries.forEachIndexed { i, kind ->
            add(Step.Rest(if (i == 0) 20 else 90))
            add(Step.Test(kind))
        }
        return@buildList
    }
    val light = dayType(day) == DayType.LIGHT
    // Перед финальным тестом меньше подходов, чтобы восстановиться.
    val sets = if (day == 13) 2 else 3
    for (ex in exercisesFor(day, level)) {
        if (ex == Exercise.SIDE_PLANK_R) continue
        for (set in 1..sets) {
            add(Step.Rest(if (light) 20 else level.rest))
            add(Step.Work(ex, amountFor(ex, day, level), set, sets))
            if (ex == Exercise.SIDE_PLANK_L) {
                // Стороны чередуются: левая, перевернулся, правая.
                add(Step.Rest(10))
                add(Step.Work(Exercise.SIDE_PLANK_R, amountFor(Exercise.SIDE_PLANK_R, day, level), set, sets))
            }
        }
    }
    if (!light) {
        add(Step.Rest(10))
        add(Step.Work(Exercise.FOLD, 30))
        add(Step.Rest(10))
        add(Step.Work(Exercise.CHILD, 30))
    }
}

fun durationSeconds(steps: List<Step>): Int = steps.sumOf {
    when (it) {
        is Step.Rest -> it.seconds
        is Step.Work -> if (it.exercise.timed) it.amount else it.amount * 3
        is Step.Test -> 60
    }
}

fun minutesFor(day: Int, level: Level) = (durationSeconds(stepsFor(day, level)) / 60.0).roundToInt()

fun showerSeconds(day: Int): Int = (((15 + (day - 1) * 45.0 / 13) / 5).roundToInt() * 5).coerceIn(15, 60)

fun plural(n: Int, one: String, few: String, many: String): String {
    val a = n % 100
    val b = n % 10
    return if (a in 11..14) many else if (b == 1) one else if (b in 2..4) few else many
}

fun amountText(ex: Exercise, amount: Int) =
    if (ex.timed) "$amount сек" else "$amount ${plural(amount, "раз", "раза", "раз")}"

fun clock(seconds: Int) = "%d:%02d".format(seconds / 60, seconds % 60)
