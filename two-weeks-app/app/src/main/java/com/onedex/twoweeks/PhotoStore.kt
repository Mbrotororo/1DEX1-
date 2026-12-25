package com.onedex.twoweeks

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.net.Uri
import androidx.exifinterface.media.ExifInterface
import java.io.File

enum class Slot(val title: String) { BEFORE("До"), AFTER("После") }

/** Фото лежат только во внутренней памяти приложения. */
class PhotoStore(private val context: Context) {
    private fun file(slot: Slot) = File(context.filesDir, "${slot.name.lowercase()}.jpg")

    fun load(slot: Slot): Bitmap? = file(slot).takeIf { it.exists() }?.let { BitmapFactory.decodeFile(it.path) }

    fun delete(slot: Slot) { file(slot).delete() }

    /** false, если файл не открылся как картинка; старое фото при этом остаётся. */
    fun import(slot: Slot, uri: Uri): Boolean = runCatching {
        val tmp = File(context.cacheDir, "import_${slot.name}")
        try {
            context.contentResolver.openInputStream(uri)!!.use { i -> tmp.outputStream().use { i.copyTo(it) } }
            val bmp = decode(tmp) ?: return false
            val out = File(context.filesDir, "${slot.name}.tmp")
            out.outputStream().use { bmp.compress(Bitmap.CompressFormat.JPEG, 90, it) }
            out.renameTo(file(slot))
        } finally {
            tmp.delete()
        }
    }.getOrDefault(false)

    private fun decode(f: File): Bitmap? {
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(f.path, bounds)
        val longest = maxOf(bounds.outWidth, bounds.outHeight)
        if (longest <= 0) return null
        var sample = 1
        while (longest / (sample * 2) >= MAX) sample *= 2
        val raw = BitmapFactory.decodeFile(f.path, BitmapFactory.Options().apply { inSampleSize = sample }) ?: return null
        val exif = ExifInterface(f)
        val m = Matrix()
        if (exif.isFlipped) m.postScale(-1f, 1f)
        m.postRotate(exif.rotationDegrees.toFloat())
        val scale = MAX.toFloat() / maxOf(raw.width, raw.height)
        if (scale < 1f) m.postScale(scale, scale)
        return Bitmap.createBitmap(raw, 0, 0, raw.width, raw.height, m, true)
    }

    companion object { const val MAX = 1600 }
}
