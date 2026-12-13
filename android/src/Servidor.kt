package ar.familytv.piloto

import java.net.HttpURLConnection
import java.net.Proxy
import java.net.URL
import java.util.UUID
import org.json.JSONObject
import org.json.JSONArray

// Solo para el laboratorio con puente local. Nunca sigue redirecciones.
class Servidor(val perfil:UUID, val nivel:Int) {
    private fun pedir(metodo:String, ruta:String, datos:JSONObject?=null):JSONObject {
        val url=URL("http://127.0.0.1:18761/perfiles/$perfil$ruta")
        val c=url.openConnection(Proxy.NO_PROXY) as HttpURLConnection
        try {
            c.connectTimeout=1800
            c.readTimeout=3000
            c.instanceFollowRedirects=false
            c.useCaches=false
            c.requestMethod=metodo
            if(datos!=null) {
                c.doOutput=true
                c.setRequestProperty("Content-Type","application/json")
                c.outputStream.use { it.write(datos.toString().toByteArray()) }
            }
            check(c.responseCode in 200..201)
            return JSONObject(c.inputStream.bufferedReader().use { it.readText() })
        } finally { c.disconnect() }
    }
    fun conectar():Int {
        val alta=pedir("PUT","",JSONObject().put("nivel",nivel))
        check(alta.getString("perfil")==perfil.toString() && alta.getInt("nivel")==nivel)
        return saldo()
    }
    fun saldo()=pedir("GET","/saldo").getInt("disponible_s").also { require(it in 0..3600) }
    fun nuevo(tipo:String):Pair<UUID,JSONObject> {
        val r=pedir("POST","/retos",JSONObject().put("tipo",tipo))
        val f=r.getJSONObject("ficha")
        require(f.getString("tipo")==tipo && f.getInt("nivel")==nivel)
        if(tipo=="lectura") require(f.getString("texto").isNotBlank() && f.getString("titulo").isNotBlank())
        val opciones=f.getJSONObject("opciones")
        val a=JSONArray()
        for(k in listOf("A","B","C")) a.put(opciones.get(k).toString())
        f.put("opciones",a).put("pregunta",f.getString("consigna"))
        return UUID.fromString(r.getString("reto")) to f
    }
    fun responder(id:UUID,opcion:Int):Pair<String?,Int> {
        val r=pedir("POST","/retos/$id/responder",JSONObject().put("opcion","ABC"[opcion].toString()))
        return if(r.getBoolean("correcta")) null to saldo() else r.getString("pista") to 0
    }
}
