package ar.familytv.piloto

import java.net.HttpURLConnection
import java.net.Proxy
import java.net.URL
import java.util.UUID
import org.json.JSONObject
import org.json.JSONArray

// El certificado está restringido por la configuración de red de Android.
class Servidor(val perfil:UUID, val nivel:Int, private val tv:Identidad) {
    private fun pedir(metodo:String, ruta:String, datos:JSONObject?=null, adulto:Boolean=false):JSONObject {
        val base=if(adulto) "/adultos" else "/perfiles/$perfil"
        val url=URL("https://${tv.host}:18762$base$ruta")
        val c=url.openConnection(Proxy.NO_PROXY) as HttpURLConnection
        try {
            c.connectTimeout=1800
            c.readTimeout=3000
            c.instanceFollowRedirects=false
            c.useCaches=false
            c.requestMethod=metodo
            c.setRequestProperty("Authorization","Bearer ${tv.token}")
            if(datos!=null) {
                c.doOutput=true
                c.setRequestProperty("Content-Type","application/json")
                c.outputStream.use { it.write(datos.toString().toByteArray()) }
            }
            check(c.responseCode in 200..201)
            return JSONObject(c.inputStream.bufferedReader().use { it.readText() })
        } finally { c.disconnect() }
    }
    fun verificar(pin:String)=pedir("POST","/verificar",JSONObject().put("pin",pin),true)
    fun vigente(token:String,cerrar:Boolean=false)=pedir("POST","/sesion",
        JSONObject().put("sesion",token).put("cerrar",cerrar),true).getBoolean("activa")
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
    fun iniciar(solicitud:UUID, app:String):Long {
        val r=pedir("POST","/youtube",JSONObject().put("solicitud",solicitud.toString()).put("app",app))
        check(r.getString("sesion")==solicitud.toString())
        return r.getLong("restante_ms").also {require(it in 1L..3600000L)}
    }
    fun cerrar(id:UUID){ pedir("POST","/youtube/$id/cerrar") }
}
