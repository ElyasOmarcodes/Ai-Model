package com.aljawhar.sample

import android.content.ContentValues
import android.graphics.Bitmap
import android.os.Build
import android.os.Bundle
import android.provider.MediaStore
import android.widget.Button
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.aljawhar.template.AljawharPostView

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val post = findViewById<AljawharPostView>(R.id.post)
        // From code:
        // post.title = "عنوان الخبر"
        // post.setPhoto(bitmap)            or   Glide.with(this).load(url).into(post.photoImageView)

        findViewById<Button>(R.id.share).setOnClickListener {
            val bmp = post.renderBitmap(2160)   // 2160 x 2700 PNG
            saveToGallery(bmp)
        }
    }

    private fun saveToGallery(bmp: Bitmap) {
        val values = ContentValues().apply {
            put(MediaStore.Images.Media.DISPLAY_NAME, "aljawhar_${System.currentTimeMillis()}.png")
            put(MediaStore.Images.Media.MIME_TYPE, "image/png")
            if (Build.VERSION.SDK_INT >= 29) put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/Aljawhar")
        }
        val uri = contentResolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values) ?: return
        contentResolver.openOutputStream(uri)?.use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) }
        Toast.makeText(this, "Saved", Toast.LENGTH_SHORT).show()
    }
}
