package com.aljawhar.template

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.test.core.app.ApplicationProvider
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File

/**
 * Renders the template with Robolectric's native graphics and writes PNGs, so the
 * output can be compared with the original artwork.
 * Output folder: system property "aljawhar.renderDir" (default: build/aljawhar-render).
 */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [34], qualifiers = "w411dp-h891dp-xxhdpi")
class AljawharPostViewRenderTest {

    private val outDir = File(System.getProperty("aljawhar.renderDir") ?: "build/aljawhar-render").apply { mkdirs() }

    private fun save(bmp: Bitmap, name: String) =
        File(outDir, name).outputStream().use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) }

    @Test
    fun rendersFullPost() {
        val view = AljawharPostView(ApplicationProvider.getApplicationContext())
        view.title = "تصعيـــــد جديـــــد فـــــي غـــــزة\nوالمفاوضات تواجه مأزقا جديداً"
        System.getProperty("aljawhar.photo")?.let { view.setPhoto(BitmapFactory.decodeFile(it)) }
        val bmp = view.renderBitmap(2160)
        assertEquals(2160, bmp.width)
        assertEquals(2700, bmp.height)
        save(bmp, "full.png")
    }

    @Test
    fun rendersEmptyPostAndOneLineTitle() {
        val ctx = ApplicationProvider.getApplicationContext<android.content.Context>()
        save(AljawharPostView(ctx).renderBitmap(1080), "blank.png")
        val one = AljawharPostView(ctx).apply { title = "عاجل: خبر من سطر واحد" }
        save(one.renderBitmap(1080), "one-line.png")
    }
}
