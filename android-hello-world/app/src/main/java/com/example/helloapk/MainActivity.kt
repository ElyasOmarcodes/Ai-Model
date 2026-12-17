package com.example.helloapk

import android.app.Activity
import android.os.Bundle
import android.view.Gravity
import android.widget.TextView

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val message = TextView(this).apply {
            text = "Hello, World!"
            textSize = 30f
            gravity = Gravity.CENTER
        }

        setContentView(message)
    }
}
