package com.itsaky.androidide.bomoko

import android.app.Activity
import android.app.AlertDialog
import android.content.ContentValues
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import android.provider.Settings
import android.widget.ProgressBar
import android.widget.TextView
import android.widget.Toast
import androidx.core.content.FileProvider
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

/**
 * Mise à jour pilotée par Pastebin.
 * Contenu JSON du paste (URL « raw ») :
 * {"versionCode":2,"versionName":"1.1","url":"https://.../Bomoko-CODE.apk",
 *  "changelog":"- Nouveautés...","force":false}
 */
object UpdateManager {
	/** TODO : remplacer par votre URL RAW Pastebin (https://pastebin.com/raw/XXXXXXXX). */
	const val PASTEBIN_RAW_URL = "https://pastebin.com/raw/REPLACE_ME"

	private val scope = CoroutineScope(Dispatchers.Main)
	private var checked = false

	class Info(val code: Long, val name: String, val url: String, val log: String, val force: Boolean)

	fun check(a: Activity, manual: Boolean = false) {
		if (checked && !manual) return
		checked = true
		scope.launch {
			val info = withContext(Dispatchers.IO) { runCatching { fetch() }.getOrNull() }
			if (info == null) {
				if (manual) Toast.makeText(a, "Impossible de vérifier les mises à jour", Toast.LENGTH_SHORT).show()
				return@launch
			}
			val cur = a.packageManager.getPackageInfo(a.packageName, 0).let {
				if (Build.VERSION.SDK_INT >= 28) it.longVersionCode else @Suppress("DEPRECATION") it.versionCode.toLong()
			}
			if (info.code > cur && !a.isFinishing) showUpdate(a, info)
			else if (manual) Toast.makeText(a, "Vous êtes à jour ✔", Toast.LENGTH_SHORT).show()
		}
	}

	private fun fetch(): Info {
		val c = URL(PASTEBIN_RAW_URL).openConnection() as HttpURLConnection
		c.connectTimeout = 8000; c.readTimeout = 8000
		val j = JSONObject(c.inputStream.bufferedReader().use { it.readText() }.trim())
		return Info(j.getLong("versionCode"), j.optString("versionName"), j.getString("url"),
			j.optString("changelog"), j.optBoolean("force", false))
	}

	private fun showUpdate(a: Activity, i: Info) {
		val b = AlertDialog.Builder(a).setTitle("Mise à jour disponible — v${i.name}")
			.setMessage(if (i.log.isBlank()) "Une nouvelle version est disponible." else i.log)
			.setCancelable(!i.force)
			.setPositiveButton("Télécharger", null)
		if (!i.force) b.setNegativeButton("Plus tard", null)
		val dlg = b.create(); dlg.show()
		// Garder la boîte ouverte pendant le téléchargement
		dlg.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener { dlg.dismiss(); download(a, i) }
	}

	private fun download(a: Activity, i: Info) {
		val bar = ProgressBar(a, null, android.R.attr.progressBarStyleHorizontal).apply { max = 100; setPadding(48, 32, 48, 0) }
		val txt = TextView(a).apply { text = "Téléchargement…"; setPadding(48, 32, 48, 0) }
		val box = android.widget.LinearLayout(a).apply { orientation = android.widget.LinearLayout.VERTICAL; addView(txt); addView(bar) }
		var job: Job? = null
		val dlg = AlertDialog.Builder(a).setTitle("Mise à jour").setView(box).setCancelable(false)
			.setNegativeButton("Annuler") { _, _ -> job?.cancel() }.show()
		job = scope.launch {
			val f = withContext(Dispatchers.IO) {
				runCatching {
					val dir = File(a.getExternalFilesDir(null), "updates").apply { mkdirs() }
					val out = File(dir, "Bomoko-CODE-${i.name}.apk")
					val c = URL(i.url).openConnection() as HttpURLConnection
					c.connectTimeout = 15000; c.readTimeout = 15000
					val total = c.contentLengthLong
					c.inputStream.use { inp -> out.outputStream().use { o ->
						val buf = ByteArray(64 * 1024); var done = 0L; var n: Int; var last = -1
						while (inp.read(buf).also { n = it } > 0) {
							o.write(buf, 0, n); done += n
							if (total > 0) { val p = (done * 100 / total).toInt()
								if (p != last) { last = p; withContext(Dispatchers.Main) { bar.progress = p; txt.text = "Téléchargement… $p %" } } }
						}
					} }
					out
				}.getOrNull()
			}
			dlg.dismiss()
			if (f == null) { Toast.makeText(a, "Échec du téléchargement", Toast.LENGTH_LONG).show(); return@launch }
			askInstall(a, f)
		}
	}

	private fun askInstall(a: Activity, f: File) {
		AlertDialog.Builder(a).setTitle("Téléchargement terminé")
			.setMessage("Installer directement (mise à jour par-dessus, données conservées), ou désinstaller d'abord ?\n\n⚠ Désinstaller efface les données de l'application. L'APK sera copié dans Téléchargements pour réinstallation.")
			.setPositiveButton("Installer") { _, _ -> install(a, f) }
			.setNeutralButton("Désinstaller d'abord") { _, _ -> uninstall(a, f) }
			.setNegativeButton("Annuler", null).show()
	}

	private fun install(a: Activity, f: File) {
		if (Build.VERSION.SDK_INT >= 26 && !a.packageManager.canRequestPackageInstalls()) {
			Toast.makeText(a, "Autorisez l'installation depuis cette application, puis réessayez", Toast.LENGTH_LONG).show()
			a.startActivity(Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:${a.packageName}"))); return
		}
		val uri = FileProvider.getUriForFile(a, "${a.packageName}.providers.fileprovider", f)
		a.startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(uri, "application/vnd.android.package-archive")
			.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK))
	}

	private fun uninstall(a: Activity, f: File) {
		val saved = runCatching { copyToDownloads(a, f) }.getOrDefault(false)
		Toast.makeText(a, if (saved) "APK enregistré dans Téléchargements/${f.name}" else "Copie dans Téléchargements impossible", Toast.LENGTH_LONG).show()
		a.startActivity(Intent(Intent.ACTION_DELETE, Uri.parse("package:${a.packageName}")))
	}

	private fun copyToDownloads(a: Activity, f: File): Boolean {
		if (Build.VERSION.SDK_INT >= 29) {
			val v = ContentValues().apply {
				put(MediaStore.Downloads.DISPLAY_NAME, f.name)
				put(MediaStore.Downloads.MIME_TYPE, "application/vnd.android.package-archive")
				put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
			}
			val u = a.contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v) ?: return false
			a.contentResolver.openOutputStream(u)?.use { o -> f.inputStream().use { it.copyTo(o) } }; return true
		}
		f.copyTo(File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), f.name), true); return true
	}
}
