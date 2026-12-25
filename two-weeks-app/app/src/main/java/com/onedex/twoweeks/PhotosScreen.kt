package com.onedex.twoweeks

import android.graphics.Bitmap
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

@Composable
fun PhotosScreen(vm: AppViewModel) = Page("До и после", { vm.screen = Screen.HOME }) {
    val before = vm.photos[Slot.BEFORE]
    val after = vm.photos[Slot.AFTER]
    val afterOpen = vm.state.done >= DAYS - 1
    var target by remember { mutableStateOf(Slot.BEFORE) }
    var deleting by remember { mutableStateOf<Slot?>(null) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null) vm.importPhoto(target, uri)
    }
    fun pick(slot: Slot) {
        target = slot
        picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
    }

    if (before != null && after != null) Compare(before, after)
    else (after ?: before)?.let { Photo(it, if (it === before) "Фото до" else "Фото после", Modifier.fillMaxWidth().aspectRatio(0.75f)) }
        ?: Text("Добавь фото перед первой тренировкой. Для «после» встань на то же место, при том же свете.", style = Text16, color = Dust)

    if (vm.photoError) Text("Это фото не открылось. Выбери другое.", style = Text16, color = Ice, modifier = Modifier.padding(top = 12.dp))

    Slot.entries.forEach { slot ->
        val has = slot in vm.photos
        val open = slot == Slot.BEFORE || afterOpen || has
        Row(Modifier.fillMaxWidth().padding(top = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            Text(slot.title, style = Heading, modifier = Modifier.weight(1f))
            if (!open) Text("Откроется на 14-й день", style = Text14, color = Dust)
            else QuietButton(if (has) "Заменить" else "Добавить") { pick(slot) }
            if (has) QuietButton("Удалить") { deleting = slot }
        }
    }
    Text("Фото хранятся только в этом приложении. Удалишь приложение, удалятся и они.", style = Text14, color = Dust, modifier = Modifier.padding(vertical = 16.dp))

    deleting?.let { slot ->
        AlertDialog(
            onDismissRequest = { deleting = null },
            title = { Text("Удалить фото «${slot.title.lowercase()}»?") },
            text = { Text("В галерее телефона оригинал останется.") },
            confirmButton = { QuietButton("Удалить") { vm.deletePhoto(slot); deleting = null } },
            dismissButton = { QuietButton("Отмена") { deleting = null } },
        )
    }
}

@Composable
private fun Photo(bmp: Bitmap, label: String, modifier: Modifier) = Image(
    remember(bmp) { bmp.asImageBitmap() }, label, modifier.clip(RoundedCornerShape(6.dp)), contentScale = ContentScale.Crop,
)

@Composable
fun Compare(before: Bitmap, after: Bitmap) = Column {
    var split by remember { mutableFloatStateOf(0.5f) }
    Box(Modifier.fillMaxWidth().aspectRatio(0.75f).background(Panel)) {
        Photo(before, "Фото до", Modifier.fillMaxSize())
        Photo(after, "Фото после", Modifier.fillMaxSize().drawWithContent {
            val x = size.width * split
            clipRect(left = x) { this@drawWithContent.drawContent() }
            drawLine(Chalk, Offset(x, 0f), Offset(x, size.height), 3.dp.toPx())
        })
    }
    Row(Modifier.fillMaxWidth(), Arrangement.SpaceBetween) {
        Text("До", style = Text14, color = Dust); Text("После", style = Text14, color = Dust)
    }
    Slider(split, { split = it }, Modifier.semantics { contentDescription = "Граница между фото до и после" })
}
