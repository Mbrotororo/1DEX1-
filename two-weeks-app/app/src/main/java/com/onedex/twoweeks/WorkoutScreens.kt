package com.onedex.twoweeks

import android.media.AudioManager
import android.media.ToneGenerator
import android.os.SystemClock
import android.os.VibrationEffect
import android.os.Vibrator
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.delay

/** Тикает, только пока приложение на экране: свернул, значит пауза. */
@Composable
fun Ticker(key: Any?, onTick: (Long) -> Unit) {
    val owner = LocalLifecycleOwner.current
    val tick by rememberUpdatedState(onTick)
    val view = LocalView.current
    DisposableEffect(view) { view.keepScreenOn = true; onDispose { view.keepScreenOn = false } }
    LaunchedEffect(key, owner) {
        owner.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            var last = SystemClock.elapsedRealtime()
            while (true) {
                delay(100)
                val now = SystemClock.elapsedRealtime()
                tick(now - last)
                last = now
            }
        }
    }
}

/** Сигнал и вибрация в конце шага. */
@Composable
fun rememberSignal(): () -> Unit {
    val context = LocalContext.current
    // На некоторых телефонах ToneGenerator не создаётся, тогда остаётся вибрация.
    val tone = remember { runCatching { ToneGenerator(AudioManager.STREAM_MUSIC, 80) }.getOrNull() }
    DisposableEffect(Unit) { onDispose { tone?.release() } }
    return {
        tone?.startTone(ToneGenerator.TONE_PROP_BEEP2, 250)
        context.getSystemService(Vibrator::class.java)
            ?.vibrate(VibrationEffect.createOneShot(250, VibrationEffect.DEFAULT_AMPLITUDE))
    }
}

@Composable
fun WorkoutScreen(vm: AppViewModel) {
    val session = vm.session ?: return
    var leaving by remember { mutableStateOf(false) }
    val signal = rememberSignal()
    Ticker(session) { if (!leaving && vm.tick(it)) signal() }
    BackHandler { leaving = true }

    val step = session.step ?: return
    val strength = vm.state.done / DAYS.toFloat()
    Column(Modifier.fillMaxSize().systemBarsPadding().padding(20.dp)) {
        LinearProgressIndicator(
            { session.index / session.steps.size.toFloat() }, Modifier.fillMaxWidth().height(6.dp),
            color = Marker, trackColor = Panel, drawStopIndicator = {},
        )
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text("День ${vm.state.day}", style = Heading, color = Dust, modifier = Modifier.weight(1f))
            QuietButton("Выйти") { leaving = true }
        }
        Column(
            Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()),
            horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center,
        ) {
            when (step) {
                is Step.Work -> WorkStep(step, session, strength)
                is Step.Rest -> RestStep(session, strength)
                is Step.Test -> TestStep(step.kind, session, strength)
            }
        }
        when (step) {
            is Step.Work -> if (step.exercise.timed) {
                BigButton(if (session.paused) "Продолжить" else "Пауза") { session.paused = !session.paused }
                QuietButton("Пропустить", Modifier.align(Alignment.CenterHorizontally)) { vm.nextStep() }
            } else BigButton("Готово") { vm.nextStep() }
            is Step.Rest -> {
                BigButton("Дальше") { vm.nextStep() }
                QuietButton("Ещё 20 секунд", Modifier.align(Alignment.CenterHorizontally)) { session.extendRest(20) }
            }
            is Step.Test -> if (step.kind.hold) {
                if (!session.started) BigButton("Старт") { session.startTest() }
                else BigButton("Стоп", enabled = session.leadSeconds == 0) { vm.saveTest(step.kind, session.testSeconds) }
            } else key(session.index) { CountInput { vm.saveTest(step.kind, it) } }
        }
    }
    if (leaving) AlertDialog(
        onDismissRequest = { leaving = false },
        title = { Text("Прервать тренировку?") },
        text = { Text("Место сохранится, сегодня можно продолжить с этого шага.") },
        confirmButton = { QuietButton("Выйти") { vm.leaveWorkout() } },
        dismissButton = { QuietButton("Остаться") { leaving = false } },
    )
}

@Composable
private fun WorkStep(step: Step.Work, session: Session, strength: Float) {
    Text(step.exercise.title, style = Title, textAlign = TextAlign.Center)
    Text(step.exercise.cue, style = Text16, color = Dust, textAlign = TextAlign.Center)
    Figure(step.exercise, strength, Modifier.fillMaxWidth().height(260.dp), moving = !session.paused)
    Text(if (step.exercise.timed) clock(session.remainingSeconds) else "× ${step.amount}", style = Huge)
    if (step.sets > 1) Text("Подход ${step.set} из ${step.sets}", style = Heading, color = Dust)
}

@Composable
private fun RestStep(session: Session, strength: Float) {
    Text("Отдых", style = Title)
    Text(clock(session.remainingSeconds), style = Huge, color = Ice)
    when (val next = session.nextWork) {
        is Step.Work -> {
            Figure(next.exercise, strength, Modifier.fillMaxWidth().height(200.dp))
            Text("Дальше: ${next.exercise.title}", style = Heading, textAlign = TextAlign.Center)
            Text(amountText(next.exercise, next.amount), style = Text16, color = Dust)
        }
        is Step.Test -> {
            Figure(next.kind.exercise, strength, Modifier.fillMaxWidth().height(200.dp))
            Text("Дальше тест: ${next.kind.title}", style = Heading, textAlign = TextAlign.Center)
        }
        else -> Unit
    }
}

@Composable
private fun TestStep(kind: TestKind, session: Session, strength: Float) {
    Text(kind.title, style = Title, textAlign = TextAlign.Center)
    Text(kind.hint, style = Text16, color = Dust, textAlign = TextAlign.Center)
    Figure(kind.exercise, strength, Modifier.fillMaxWidth().height(240.dp))
    if (kind.hold) {
        if (session.started && session.leadSeconds > 0) {
            Text("${session.leadSeconds}", style = Huge, color = Ice)
            Text("Встань в позицию", style = Heading, color = Dust)
        } else Text(clock(session.testSeconds), style = Huge)
    }
    if (kind == TestKind.SQUATS) MinuteTimer()
}

/** Минута для приседаний; результат вводится отдельно. */
@Composable
private fun MinuteTimer() {
    var left by remember { mutableLongStateOf(60_000L) }
    var running by remember { mutableStateOf(false) }
    val signal = rememberSignal()
    if (running) Ticker(Unit) {
        left = (left - it).coerceAtLeast(0)
        if (left == 0L) { running = false; signal() }
    }
    Text(clock(((left + 999) / 1000).toInt()), style = Title)
    QuietButton(if (running) "Сбросить" else "Запустить минуту") { left = 60_000L; running = !running }
}

@Composable
private fun CountInput(onSave: (Int) -> Unit) {
    var n by remember { mutableIntStateOf(0) }
    Row(Modifier.fillMaxWidth().padding(bottom = 12.dp), Arrangement.SpaceBetween, Alignment.CenterVertically) {
        QuietButton("−5") { n = (n - 5).coerceAtLeast(0) }
        QuietButton("−1") { n = (n - 1).coerceAtLeast(0) }
        Text("$n", style = Title)
        QuietButton("+1") { n = (n + 1).coerceAtMost(300) }
        QuietButton("+5") { n = (n + 5).coerceAtMost(300) }
    }
    BigButton("Записать") { onSave(n) }
}

@Composable
fun FinishedScreen(vm: AppViewModel) = Column(
    Modifier.fillMaxSize().systemBarsPadding().padding(20.dp), Arrangement.Center, Alignment.CenterHorizontally,
) {
    val s = vm.state
    Figure(Exercise.JACK, s.done / DAYS.toFloat(), Modifier.size(220.dp))
    Text(if (s.complete) "Две недели пройдены" else "День ${s.done} пройден", style = Title, textAlign = TextAlign.Center)
    PaperCalendar(s.done, 0, Modifier.padding(vertical = 20.dp))
    when {
        s.complete -> BigButton("Посмотреть результат") { vm.screen = Screen.RESULTS }
        s.done == 1 && Slot.BEFORE !in vm.photos -> {
            BigButton("Добавить фото «до»") { vm.screen = Screen.PHOTOS }
            QuietButton("На главный") { vm.screen = Screen.HOME }
        }
        else -> BigButton("На главный") { vm.screen = Screen.HOME }
    }
}

@Composable
fun ShowerScreen(vm: AppViewModel) = Page("Холодный душ", { vm.screen = Screen.HOME }) {
    val total = showerSeconds(vm.state.showerDay(vm.today)) * 1000L
    var left by remember { mutableLongStateOf(total) }
    var running by remember { mutableStateOf(false) }
    val signal = rememberSignal()
    if (running) Ticker(Unit) {
        left = (left - it).coerceAtLeast(0)
        if (left == 0L) { running = false; signal() }
    }
    Text(clock(((left + 999) / 1000).toInt()), style = Huge, color = Ice, modifier = Modifier.align(Alignment.CenterHorizontally))
    Text("Начни с прохладной воды и убавляй постепенно. Дыши медленно, дыхание не задерживай.", style = Text16)
    Text(
        "Пропусти, если болеешь или есть проблемы с сердцем или давлением. Закружилась голова или онемели руки: сразу выключай холодную воду.",
        style = Text14, color = Dust, modifier = Modifier.padding(vertical = 14.dp),
    )
    when {
        left == 0L -> BigButton("Готово") { vm.finishShower() }
        running -> BigButton("Стоп") { running = false }
        else -> BigButton(if (left == total) "Старт" else "Продолжить") { running = true }
    }
}
