package ar.familytv.piloto

import android.content.Context
import java.security.SecureRandom
import java.security.MessageDigest

class Identidad(contexto:Context){
    private val prefs=contexto.getSharedPreferences("familia",Context.MODE_PRIVATE)
    private fun hex(datos:ByteArray)=datos.joinToString(""){"%02x".format(it.toInt() and 255)}
    val token=prefs.getString("dispositivo",null) ?: hex(ByteArray(32).also { SecureRandom().nextBytes(it) }).also {
        check(prefs.edit().putString("dispositivo",it).commit())
    }
    val huella=hex(MessageDigest.getInstance("SHA-256").digest(token.toByteArray()))
    val host=contexto.assets.open("host.txt").bufferedReader().use { it.readText().trim() }
}
