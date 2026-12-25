package com.onedex.twoweeks

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

val Wall = Color(0xFF25292D)
val Panel = Color(0xFF31373C)
val Chalk = Color(0xFFF7F6F2)
val Dust = Color(0xFFB4BBC0)
val Paper = Color(0xFFF1EDE2)
val PaperInk = Color(0xFF2A2622)
val Marker = Color(0xFFD8352A)
val Ice = Color(0xFF9AD7EA)

private val Display = FontFamily(Font(R.font.oswald_medium, FontWeight.Medium), Font(R.font.oswald_bold, FontWeight.Bold))
private val Body = FontFamily(Font(R.font.rubik, FontWeight.Normal), Font(R.font.rubik_medium, FontWeight.Medium))

val Huge = TextStyle(fontFamily = Display, fontWeight = FontWeight.Bold, fontSize = 84.sp, lineHeight = 92.sp, fontFeatureSettings = "tnum")
val Title = TextStyle(fontFamily = Display, fontWeight = FontWeight.Bold, fontSize = 34.sp, lineHeight = 42.sp)
val Heading = TextStyle(fontFamily = Display, fontWeight = FontWeight.Medium, fontSize = 22.sp, lineHeight = 29.sp)
val Text16 = TextStyle(fontFamily = Body, fontSize = 16.sp, lineHeight = 23.sp)
val Text14 = TextStyle(fontFamily = Body, fontSize = 14.sp, lineHeight = 20.sp)

@Composable
fun AppTheme(content: @Composable () -> Unit) = MaterialTheme(
    colorScheme = darkColorScheme(
        primary = Chalk, onPrimary = Wall, background = Wall, onBackground = Chalk, surface = Panel, onSurface = Chalk,
        surfaceContainerHigh = Panel, onSurfaceVariant = Dust, secondary = Ice, secondaryContainer = Color(0xFF59636A), error = Marker,
    ),
    typography = Typography(bodyLarge = Text16, bodyMedium = Text14, labelLarge = Text16.copy(fontWeight = FontWeight.Medium), headlineSmall = Heading),
) {
    Surface(Modifier.fillMaxSize(), color = Wall, contentColor = Chalk, content = content)
}

@Composable
fun BigButton(text: String, modifier: Modifier = Modifier, enabled: Boolean = true, onClick: () -> Unit) = Button(
    onClick, modifier.fillMaxWidth().heightIn(min = 58.dp), enabled, shape = RoundedCornerShape(10.dp),
    colors = ButtonDefaults.buttonColors(disabledContainerColor = Panel, disabledContentColor = Dust),
) { Text(text, style = Heading.copy(fontSize = 20.sp)) }

@Composable
fun QuietButton(text: String, modifier: Modifier = Modifier, onClick: () -> Unit) =
    TextButton(onClick, modifier.heightIn(min = 48.dp), contentPadding = PaddingValues(horizontal = 8.dp)) { Text(text, style = Text16.copy(fontWeight = FontWeight.Medium), color = Chalk) }

/** Прокручиваемая страница с заголовком и кнопкой назад. */
@Composable
fun Page(title: String, onBack: () -> Unit, content: @Composable ColumnScope.() -> Unit) = Column(
    Modifier.fillMaxSize().systemBarsPadding().verticalScroll(rememberScrollState()).padding(horizontal = 20.dp, vertical = 8.dp),
) {
    QuietButton("← Назад", Modifier.offset(x = (-8).dp), onBack)
    Text(title, style = Title, modifier = Modifier.padding(bottom = 16.dp))
    content()
}

/** Бумажный календарь на стене: пройденные дни зачёркнуты маркером. */
@Composable
fun PaperCalendar(done: Int, today: Int, modifier: Modifier = Modifier) = Column(
    modifier.fillMaxWidth().background(Paper, RoundedCornerShape(3.dp)),
) {
    Box(Modifier.fillMaxWidth().height(12.dp).background(Marker, RoundedCornerShape(topStart = 3.dp, topEnd = 3.dp)))
    Column(Modifier.padding(horizontal = 8.dp, vertical = 8.dp)) {
        for (week in 0..1) Row(Modifier.fillMaxWidth()) {
            for (i in 1..7) {
                val day = week * 7 + i
                val state = if (day <= done) "пройден" else if (day == today) "сегодня" else "впереди"
                Box(
                    Modifier.weight(1f).height(46.dp).semantics { contentDescription = "День $day, $state" },
                    contentAlignment = Alignment.Center,
                ) {
                    Text("$day", style = Heading, color = PaperInk.copy(alpha = if (day <= done) 0.55f else 1f))
                    Canvas(Modifier.size(34.dp)) {
                        val w = 3.5.dp.toPx()
                        if (day <= done) {
                            // Чуть неровно, как от руки.
                            val j = (day * 37 % 5 - 2).dp.toPx()
                            drawLine(Marker, Offset(j, 2f), Offset(size.width - j, size.height), w, StrokeCap.Round)
                            drawLine(Marker, Offset(size.width, j.coerceAtLeast(0f)), Offset(2f, size.height - 2f), w, StrokeCap.Round)
                        } else if (day == today) {
                            drawLine(Marker, Offset(4f, size.height), Offset(size.width - 4f, size.height - 3f), w, StrokeCap.Round)
                        }
                    }
                }
            }
        }
    }
}
