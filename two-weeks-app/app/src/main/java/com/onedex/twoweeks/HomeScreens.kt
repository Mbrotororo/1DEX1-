package com.onedex.twoweeks

import android.Manifest
import android.app.TimePickerDialog
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

const val SAFETY = "Остановись, если больно, кружится голова или тяжело дышать. " +
    "Если есть травма или болезнь, сначала спроси врача."

@Composable
fun LevelPicker(selected: Level?, onSelect: (Level) -> Unit) = Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
    Level.entries.forEach { level ->
        Row(
            Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp)).background(Panel)
                .selectable(level == selected, role = Role.RadioButton) { onSelect(level) }
                .padding(horizontal = 8.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            RadioButton(level == selected, null, Modifier.padding(8.dp))
            Column {
                Text(level.title, style = Heading)
                Text(level.hint, style = Text14, color = Dust)
            }
        }
    }
}

@Composable
fun WelcomeScreen(onStart: (Level) -> Unit) {
    var level by remember { mutableStateOf<Level?>(null) }
    Column(Modifier.fillMaxSize().systemBarsPadding().verticalScroll(rememberScrollState()).padding(20.dp)) {
        Figure(Exercise.SQUAT, 0.2f, Modifier.fillMaxWidth().height(200.dp))
        Text("2 недели", style = Title)
        Text("14 дней по 10–20 минут дома, без инвентаря. В первый и последний день тест: увидишь, что изменилось.", style = Text16, color = Dust)
        Text("Выбери уровень", style = Heading, modifier = Modifier.padding(top = 24.dp, bottom = 10.dp))
        LevelPicker(level) { level = it }
        Text(SAFETY, style = Text14, color = Dust, modifier = Modifier.padding(vertical = 16.dp))
        BigButton("Начать", enabled = level != null) { level?.let(onStart) }
    }
}

@Composable
fun HomeScreen(vm: AppViewModel) {
    val s = vm.state
    val level = s.level ?: Level.EASY
    val doneToday = s.doneToday(vm.today)
    Column(Modifier.fillMaxSize().systemBarsPadding().verticalScroll(rememberScrollState()).padding(horizontal = 20.dp, vertical = 12.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                // Размер в dp: число обязано помещаться рядом с человечком и при крупном шрифте.
                val big = with(LocalDensity.current) { Huge.copy(fontSize = 50.dp.toSp(), lineHeight = 62.dp.toSp()) }
                Text(if (s.complete) "14 / 14" else "День ${if (doneToday) s.done else s.day}", style = big, maxLines = 1, softWrap = false)
                Text(
                    if (s.complete) "Две недели пройдены" else if (doneToday) "На сегодня всё" else "из $DAYS",
                    style = Heading, color = Dust,
                )
            }
            Figure(null, s.done / DAYS.toFloat(), Modifier.size(136.dp))
        }
        PaperCalendar(s.done, if (doneToday || s.complete) 0 else s.day, Modifier.padding(vertical = 16.dp))

        when {
            s.complete -> {
                Text("Сравни первый и последний тест, потом добавь фото «после».", style = Text16)
                Spacer(Modifier.height(12.dp))
                BigButton("Посмотреть результат") { vm.screen = Screen.RESULTS }
            }
            doneToday -> {
                Text("День ${s.day} откроется завтра", style = Heading)
                Text("${dayType(s.day).title}, примерно ${minutesFor(s.day, level)} мин. Отдых тоже часть плана.", style = Text16, color = Dust)
            }
            else -> {
                Text(dayType(s.day).title, style = Title)
                val list = if (dayType(s.day) == DayType.TEST) TestKind.entries.map { it.title }
                else exercisesFor(s.day, level).map { "${it.title}, ${amountText(it, amountFor(it, s.day, level))}" }
                Text("Примерно ${minutesFor(s.day, level)} мин", style = Text16, color = Dust)
                Column(Modifier.padding(vertical = 10.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    list.forEach { Text(it, style = Text16) }
                }
                BigButton(if (vm.canResume) "Продолжить" else "Начать тренировку") { vm.startWorkout() }
            }
        }

        if (!s.complete || doneToday) {
            val day = s.showerDay(vm.today)
            val taken = day in s.showers
            Row(
                Modifier.padding(top = 16.dp).fillMaxWidth().clip(RoundedCornerShape(10.dp)).background(Panel)
                    .clickable(enabled = !taken) { vm.screen = Screen.SHOWER }.padding(16.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(Modifier.weight(1f)) {
                    Text("Холодный душ", style = Heading, color = Ice)
                    Text(if (taken) "Сделано" else "${showerSeconds(day)} сек, по желанию", style = Text14, color = Dust)
                }
                if (!taken) Text("Открыть", style = Text16.copy(fontWeight = FontWeight.Medium))
            }
        }
        FlowRow(Modifier.fillMaxWidth().padding(top = 8.dp), horizontalArrangement = Arrangement.SpaceBetween) {
            QuietButton("До и после") { vm.screen = Screen.PHOTOS }
            QuietButton("Результаты") { vm.screen = Screen.RESULTS }
            QuietButton("Настройки") { vm.screen = Screen.SETTINGS }
        }
    }
}

@Composable
fun ResultsScreen(vm: AppViewModel) = Page("Результаты", { vm.screen = Screen.HOME }) {
    val first = vm.state.tests[1].orEmpty()
    val last = vm.state.tests[DAYS].orEmpty()
    if (first.isEmpty()) Text("Здесь появятся цифры после теста в первый день.", style = Text16, color = Dust)
    else {
        TestKind.entries.forEach { k ->
            val a = first[k]
            val b = last[k]
            fun show(v: Int?) = v?.let { if (k.hold) clock(it) else "$it" } ?: "–"
            Column(Modifier.fillMaxWidth().padding(vertical = 10.dp)) {
                Text(k.title, style = Heading)
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(28.dp)) {
                    Column { Text(show(a), style = Title, color = Dust); Text("День 1", style = Text14, color = Dust) }
                    Column { Text(show(b), style = Title); Text("День 14", style = Text14, color = Dust) }
                    if (a != null && b != null && b != a) {
                        val d = b - a
                        Text((if (d > 0) "+" else "−") + kotlin.math.abs(d) + if (k.hold) " сек" else "", style = Heading, color = Ice)
                    }
                }
            }
            HorizontalDivider(color = Panel)
        }
        if (last.isEmpty()) Text("Второй столбец заполнится на 14-й день.", style = Text14, color = Dust, modifier = Modifier.padding(top = 12.dp))
    }
    val showers = vm.state.showers.size
    if (showers > 0) Text("Холодный душ: $showers ${plural(showers, "раз", "раза", "раз")}", style = Text16, modifier = Modifier.padding(top = 16.dp))
}

@Composable
fun SettingsScreen(vm: AppViewModel) = Page("Настройки", { vm.screen = Screen.HOME }) {
    val context = LocalContext.current
    var confirm by remember { mutableStateOf(false) }
    var denied by remember { mutableStateOf(false) }
    val reminder = vm.state.reminderMinutes
    fun pickTime() = TimePickerDialog(
        context, android.R.style.Theme_Material_Dialog_Alert,
        { _, h, m -> vm.setReminder(h * 60 + m) }, (reminder ?: 1140) / 60, (reminder ?: 1140) % 60, true,
    ).show()
    val ask = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
        denied = !ok
        if (ok) pickTime()
    }

    Text("Напоминание", style = Heading)
    Row(verticalAlignment = Alignment.CenterVertically) {
        Text(reminder?.let { "Каждый день около ${clockTime(it)}" } ?: "Выключено", style = Text16, color = Dust, modifier = Modifier.weight(1f))
        QuietButton(if (reminder == null) "Включить" else "Изменить") {
            if (Build.VERSION.SDK_INT >= 33) ask.launch(Manifest.permission.POST_NOTIFICATIONS) else pickTime()
        }
        if (reminder != null) QuietButton("Выключить") { vm.setReminder(null) }
    }
    if (denied) Text("Уведомления запрещены. Разреши их для «2 недели» в настройках телефона.", style = Text14, color = Ice)

    Text("Уровень", style = Heading, modifier = Modifier.padding(top = 20.dp, bottom = 10.dp))
    LevelPicker(vm.state.level) { if (it != vm.state.level) vm.setLevel(it) }

    Text(SAFETY, style = Text14, color = Dust, modifier = Modifier.padding(top = 20.dp))
    QuietButton("Начать 2 недели заново", Modifier.offset(x = (-8).dp).padding(top = 8.dp)) { confirm = true }
    if (confirm) AlertDialog(
        onDismissRequest = { confirm = false },
        title = { Text("Начать заново?") },
        text = { Text("Дни, тесты и душ сотрутся. Фото останутся.") },
        confirmButton = { QuietButton("Стереть и начать") { vm.restart() } },
        dismissButton = { QuietButton("Отмена") { confirm = false } },
    )
}

fun clockTime(minutes: Int) = "%02d:%02d".format(minutes / 60, minutes % 60)
