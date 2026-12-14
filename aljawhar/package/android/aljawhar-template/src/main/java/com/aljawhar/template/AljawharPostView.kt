package com.aljawhar.template

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.drawable.Drawable
import android.net.Uri
import android.text.SpannableStringBuilder
import android.text.Spanned
import android.text.style.ScaleXSpan
import android.util.AttributeSet
import android.util.TypedValue
import android.view.LayoutInflater
import android.view.View
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.TextView
import androidx.annotation.DrawableRes

/**
 * Aljawhar news-post template (4:5).
 *
 * Every element is placed on the same 1024 x 1280 design grid as the original artwork, so the
 * view looks identical at any size. The artwork itself is two VectorDrawables
 * (`aljawhar_post_base` under the photo, `aljawhar_post_overlay` above it); the photo and the
 * title are ordinary views you can change from code or XML.
 *
 * XML:
 * ```
 * <com.aljawhar.template.AljawharPostView
 *     android:layout_width="match_parent"
 *     android:layout_height="wrap_content"
 *     app:postTitle="تصعيد جديد في غزة"
 *     app:postPhoto="@drawable/my_photo" />
 * ```
 */
class AljawharPostView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
    defStyleAttr: Int = 0,
) : FrameLayout(context, attrs, defStyleAttr) {

    private val baseView: ImageView
    private val photoView: ImageView
    private val overlayView: ImageView
    private val titleView: TextView

    init {
        LayoutInflater.from(context).inflate(R.layout.aljawhar_post_view, this, true)
        baseView = findViewById(R.id.aljawhar_base)
        photoView = findViewById(R.id.aljawhar_photo)
        overlayView = findViewById(R.id.aljawhar_overlay)
        titleView = findViewById(R.id.aljawhar_title)
        titleView.paint.style = Paint.Style.FILL_AND_STROKE   // slightly heavier, like the artwork
        titleView.paint.strokeJoin = Paint.Join.ROUND

        context.obtainStyledAttributes(attrs, R.styleable.AljawharPostView, defStyleAttr, 0).apply {
            try {
                getString(R.styleable.AljawharPostView_postTitle)?.let { title = it }
                getDrawable(R.styleable.AljawharPostView_postPhoto)?.let { setPhoto(it) }
            } finally {
                recycle()
            }
        }
    }

    /** Title text. Use "\n" to choose the line break yourself; long titles wrap to two lines. */
    var title: CharSequence
        get() = titleView.text
        set(value) {
            titleView.text = tightenWordSpacing(value)
        }

    /** The artwork uses word-spacing -6 (design units): spaces are drawn at ~52% of their normal width. */
    private fun tightenWordSpacing(text: CharSequence): CharSequence {
        val sb = SpannableStringBuilder(text)
        for (i in sb.indices) {
            if (sb[i] == ' ') sb.setSpan(ScaleXSpan(WORD_SPACE_SCALE), i, i + 1, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        }
        return sb
    }

    fun setPhoto(drawable: Drawable?) = photoView.setImageDrawable(drawable)
    fun setPhoto(bitmap: Bitmap?) = photoView.setImageBitmap(bitmap)
    fun setPhoto(uri: Uri?) = photoView.setImageURI(uri)
    fun setPhotoResource(@DrawableRes resId: Int) = photoView.setImageResource(resId)

    /** The ImageView inside the frame, e.g. for Glide/Coil: `Glide.with(this).load(url).into(view.photoImageView)`. */
    val photoImageView: ImageView get() = photoView

    /** The title TextView, if you need to change its style. */
    val titleTextView: TextView get() = titleView

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        val wMode = MeasureSpec.getMode(widthMeasureSpec)
        val hMode = MeasureSpec.getMode(heightMeasureSpec)
        val wSize = MeasureSpec.getSize(widthMeasureSpec)
        val hSize = MeasureSpec.getSize(heightMeasureSpec)
        // The view always keeps the 4:5 shape of the artwork: width decides, unless only the height is known.
        val w = when {
            wMode != MeasureSpec.UNSPECIFIED -> {
                val fromHeight = hSize * DESIGN_W / DESIGN_H
                if (hMode != MeasureSpec.UNSPECIFIED && wMode == MeasureSpec.AT_MOST && fromHeight < wSize) fromHeight else wSize
            }
            hMode != MeasureSpec.UNSPECIFIED -> hSize * DESIGN_W / DESIGN_H
            else -> dp(360f).toInt()
        }
        val h = w * DESIGN_H / DESIGN_W
        setMeasuredDimension(w, h)

        val s = w / DESIGN_W.toFloat()
        fun exact(px: Float) = MeasureSpec.makeMeasureSpec(Math.round(px), MeasureSpec.EXACTLY)
        baseView.measure(exact(w.toFloat()), exact(h.toFloat()))
        overlayView.measure(exact(w.toFloat()), exact(h.toFloat()))
        photoView.measure(exact(PHOTO_W * s), exact(PHOTO_H * s))

        titleView.setTextSize(TypedValue.COMPLEX_UNIT_PX, TITLE_SIZE * s)
        titleView.paint.strokeWidth = TITLE_STROKE * s
        titleView.setLineSpacing(0f, 1f)
        val fm = titleView.paint.fontMetricsInt
        val natural = fm.descent - fm.ascent
        titleView.setLineSpacing(TITLE_LINE_GAP * s - natural, 1f)
        titleView.measure(exact(TITLE_W * s), MeasureSpec.makeMeasureSpec(0, MeasureSpec.UNSPECIFIED))
    }

    override fun onLayout(changed: Boolean, left: Int, top: Int, right: Int, bottom: Int) {
        val w = right - left
        val h = bottom - top
        val s = w / DESIGN_W.toFloat()
        baseView.layout(0, 0, w, h)
        overlayView.layout(0, 0, w, h)
        place(photoView, PHOTO_X * s, PHOTO_Y * s)

        // Title: two lines sit on the artwork's baselines (design y 932 and 1024);
        // a one-line title is centred between them.
        val firstBaseline = if (titleView.lineCount > 1) TITLE_BASELINE_1 else (TITLE_BASELINE_1 + TITLE_LINE_GAP / 2f)
        val ty = firstBaseline * s - titleView.baseline
        place(titleView, TITLE_X * s, ty)
    }

    private fun place(v: View, x: Float, y: Float) {
        val l = Math.round(x)
        val t = Math.round(y)
        v.layout(l, t, l + v.measuredWidth, t + v.measuredHeight)
    }

    /**
     * Renders the post at [width] pixels (default 2160 x 2700) for saving or sharing.
     * The vectors are drawn at full resolution, so the result is sharp.
     */
    fun renderBitmap(width: Int = 2160): Bitmap {
        val height = width * DESIGN_H / DESIGN_W
        val copy = AljawharPostView(context)
        copy.titleView.text = titleView.text
        copy.photoView.setImageDrawable(photoView.drawable?.constantState?.newDrawable(resources)?.mutate() ?: photoView.drawable)
        copy.photoView.scaleType = photoView.scaleType
        copy.measure(
            MeasureSpec.makeMeasureSpec(width, MeasureSpec.EXACTLY),
            MeasureSpec.makeMeasureSpec(height, MeasureSpec.EXACTLY),
        )
        copy.layout(0, 0, width, height)
        val bmp = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
        copy.draw(Canvas(bmp))
        return bmp
    }

    private fun dp(v: Float) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, resources.displayMetrics)

    companion object {
        /** Design grid of the artwork. */
        const val DESIGN_W = 1024
        const val DESIGN_H = 1280

        // Photo window inside the blue frame.
        const val PHOTO_X = 47f
        const val PHOTO_Y = 294f
        const val PHOTO_W = 924f
        const val PHOTO_H = 512f

        // Title block (right of the orange bar).
        const val TITLE_X = 72f
        const val TITLE_W = 928f
        const val TITLE_BASELINE_1 = 932f
        const val TITLE_SIZE = 68.4f
        const val TITLE_STROKE = 1.3f
        const val TITLE_LINE_GAP = 92f
        const val WORD_SPACE_SCALE = 0.52f
    }
}
