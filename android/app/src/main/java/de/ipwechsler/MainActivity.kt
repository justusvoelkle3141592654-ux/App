package de.ipwechsler

import android.app.Activity
import android.content.Intent
import android.net.VpnService
import android.os.Bundle
import android.text.InputType
import android.view.Gravity
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import com.wireguard.android.backend.GoBackend
import com.wireguard.android.backend.Tunnel
import com.wireguard.config.Config
import java.io.ByteArrayInputStream
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors

/**
 * Verbindet das Geraet per WireGuard mit einem eigenen Server. Dadurch sieht das Internet
 * die IP-Adresse dieses Servers statt der eigenen. Ohne Server (Konfiguration) aendert sich
 * nichts: Die App kann die oeffentliche IP nicht selbst veraendern.
 */
class MainActivity : AppCompatActivity() {

    private val io = Executors.newSingleThreadExecutor()
    private lateinit var backend: GoBackend
    private val tunnel = object : Tunnel {
        override fun getName() = "ipwechsler"
        override fun onStateChange(newState: Tunnel.State) {
            runOnUiThread { showState(newState) }
        }
    }

    private lateinit var statusView: TextView
    private lateinit var ipView: TextView
    private lateinit var configInput: EditText
    private val configFile get() = File(filesDir, "wireguard.conf")

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        backend = GoBackend(applicationContext)

        val pad = (16 * resources.displayMetrics.density).toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(pad, pad, pad, pad)
        }

        statusView = TextView(this).apply { textSize = 18f }
        ipView = TextView(this).apply { textSize = 16f; text = "Öffentliche IP: …" }
        configInput = EditText(this).apply {
            hint = "WireGuard-Konfiguration (Inhalt der .conf-Datei) hier einfügen"
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE or
                InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
            minLines = 8
            gravity = Gravity.TOP or Gravity.START
            if (configFile.exists()) setText(configFile.readText())
        }

        fun button(label: String, action: () -> Unit) = Button(this).apply {
            text = label
            setOnClickListener { action() }
        }

        root.addView(statusView)
        root.addView(ipView)
        root.addView(button("IP aktualisieren") { refreshIp() })
        root.addView(configInput)
        root.addView(button("Konfiguration aus Datei laden") { pickFile() })
        root.addView(button("Konfiguration speichern") { saveConfig() })
        root.addView(button("Verbinden (IP wechseln)") { connect() })
        root.addView(button("Trennen") { disconnect() })

        setContentView(ScrollView(this).apply { addView(root) })
        showState(backend.getState(tunnel))
        refreshIp()
    }

    private fun showState(state: Tunnel.State) {
        statusView.text = if (state == Tunnel.State.UP) "Status: verbunden" else "Status: getrennt"
    }

    private fun toast(msg: String) =
        android.widget.Toast.makeText(this, msg, android.widget.Toast.LENGTH_LONG).show()

    private fun saveConfig(): Boolean {
        val text = configInput.text.toString().trim()
        if (text.isEmpty()) {
            toast("Keine Konfiguration eingegeben.")
            return false
        }
        return try {
            Config.parse(ByteArrayInputStream(text.toByteArray()))
            configFile.writeText(text)
            toast("Konfiguration gespeichert.")
            true
        } catch (e: Exception) {
            toast("Ungültige Konfiguration: ${e.message}")
            false
        }
    }

    private fun pickFile() {
        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "*/*"
        }
        @Suppress("DEPRECATION")
        startActivityForResult(intent, REQ_FILE)
    }

    private fun connect() {
        if (!saveConfig()) return
        val prepare = VpnService.prepare(this)
        if (prepare != null) {
            @Suppress("DEPRECATION")
            startActivityForResult(prepare, REQ_VPN)
        } else {
            startTunnel()
        }
    }

    private fun startTunnel() {
        io.execute {
            try {
                val config = Config.parse(ByteArrayInputStream(configFile.readBytes()))
                backend.setState(tunnel, Tunnel.State.UP, config)
                runOnUiThread { showState(Tunnel.State.UP) }
                Thread.sleep(2000)
                loadIp()
            } catch (e: Exception) {
                runOnUiThread { toast("Verbindung fehlgeschlagen: ${e.message}") }
            }
        }
    }

    private fun disconnect() {
        io.execute {
            try {
                backend.setState(tunnel, Tunnel.State.DOWN, null)
                runOnUiThread { showState(Tunnel.State.DOWN) }
                Thread.sleep(1000)
                loadIp()
            } catch (e: Exception) {
                runOnUiThread { toast("Trennen fehlgeschlagen: ${e.message}") }
            }
        }
    }

    private fun refreshIp() {
        ipView.text = "Öffentliche IP: …"
        io.execute { loadIp() }
    }

    /** Fragt die oeffentliche IP bei api.ipify.org ab (es werden keine eigenen Daten gesendet). */
    private fun loadIp() {
        val text = try {
            val conn = URL("https://api.ipify.org").openConnection() as HttpURLConnection
            conn.connectTimeout = 8000
            conn.readTimeout = 8000
            conn.inputStream.bufferedReader().use { it.readText().trim() }
        } catch (e: Exception) {
            "nicht abrufbar"
        }
        runOnUiThread { ipView.text = "Öffentliche IP: $text" }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (resultCode != Activity.RESULT_OK) return
        when (requestCode) {
            REQ_VPN -> startTunnel()
            REQ_FILE -> data?.data?.let { uri ->
                try {
                    val text = contentResolver.openInputStream(uri)!!.bufferedReader().use { it.readText() }
                    configInput.setText(text)
                } catch (e: Exception) {
                    toast("Datei nicht lesbar: ${e.message}")
                }
            }
        }
    }

    companion object {
        private const val REQ_VPN = 1
        private const val REQ_FILE = 2
    }
}
