package com.itsaky.androidide.bomoko

import android.app.Activity
import android.app.Application
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.os.Bundle
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout

/** Filigrane « Bomoko Solution » non interactif, ajouté à toutes les activités. */
class WatermarkView(context: Context) : View(context) {
	private val p1 = Paint(Paint.ANTI_ALIAS_FLAG).apply {
		color = Color.GRAY; alpha = 38; textAlign = Paint.Align.CENTER
		typeface = android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.BOLD)
	}
	private val p2 = Paint(p1).apply { alpha = 30; typeface = android.graphics.Typeface.DEFAULT }

	init { isClickable = false; isFocusable = false; importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO }

	override fun onDraw(c: Canvas) {
		val d = resources.displayMetrics.density
		p1.textSize = 34 * d; p2.textSize = 13 * d
		val stepY = 190 * d
		var y = 0f; var row = 0
		while (y < height + stepY) {
			val x = width / 2f + if (row % 2 == 0) 0f else 60 * d
			c.save(); c.rotate(-25f, x, y)
			c.drawText("Bomoko Solution", x, y, p1)
			c.drawText("Telegram @worldsolutiontv", x, y + 22 * d, p2)
			c.restore(); y += stepY; row++
		}
	}
}

object BomokoBranding : Application.ActivityLifecycleCallbacks {
	const val TELEGRAM = "https://t.me/worldsolutiontv"
	const val WHATSAPP = "https://wa.me/243891989036"
	private const val TAG = "bomoko_watermark"

	override fun onActivityCreated(a: Activity, s: Bundle?) {}
	override fun onActivityStarted(a: Activity) {}
	override fun onActivityResumed(a: Activity) {
		val root = a.findViewById<ViewGroup>(android.R.id.content) as? FrameLayout ?: return
		if (root.findViewWithTag<View>(TAG) != null) return
		root.addView(WatermarkView(a).apply { tag = TAG },
			FrameLayout.LayoutParams(-1, -1))
	}
	override fun onActivityPaused(a: Activity) {}
	override fun onActivityStopped(a: Activity) {}
	override fun onActivitySaveInstanceState(a: Activity, o: Bundle) {}
	override fun onActivityDestroyed(a: Activity) {}
}
