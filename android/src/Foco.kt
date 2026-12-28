package ar.familytv.piloto

import javax.crypto.SecretKeyFactory
import javax.crypto.spec.PBEKeySpec

object Clave {
    fun derivar(pin: String, sal: ByteArray): ByteArray {
        require(pin.matches(Regex("[0-9]{6}")))
        val spec = PBEKeySpec(pin.toCharArray(), sal, 600000, 256)
        return try { SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).encoded }
        finally { spec.clearPassword() }
    }
}

enum class Pagina { PERFIL, INICIO, RETOS, PREGUNTA, LECTURA, RESPUESTA, GALERIA, CLAVE, ADULTO, MICRO, REGLAS }

class Foco {
    var pos = 2
    fun mover(p: Pagina, x: Int, y: Int) {
        pos = when(p) {
            Pagina.INICIO -> when {
                pos == 8 -> if(y>0) 4 else 8
                pos < 5 && y < 0 -> 8
                pos < 5 && y > 0 -> if(pos<2) 5 else if(pos==2) 6 else 7
                pos >= 5 && y < 0 -> (pos-5)*2
                pos < 5 -> (pos+x).coerceIn(0,4)
                else -> (pos+x).coerceIn(5,7)
            }
            Pagina.RETOS -> (pos/3+y).coerceIn(0,2)*3+(pos%3+x).coerceIn(0,2)
            Pagina.CLAVE -> (pos/3+y).coerceIn(0,3)*3+(pos%3+x).coerceIn(0,2)
            Pagina.PERFIL -> (pos+x+y).coerceIn(0,3)
            Pagina.PREGUNTA -> (pos+x+y).coerceIn(0,2)
            Pagina.GALERIA -> (pos+x+y+3)%3
            Pagina.ADULTO -> {
                val orden=listOf(5,6,7,0,1,2,3,4)
                orden[(orden.indexOf(pos)+x+y).coerceIn(0,7)]
            }
            else -> pos
        }
    }
}

object Panel {
    val paquetes=listOf("com.netflix.ninja","com.disney.disneyplus","com.spotify.tv.android","com.google.android.youtube.tv","com.google.android.youtube.tvmusic")
    fun bloquear(nombre:String, autorizado:String?, limite:Long, ahora:Long):Int {
        val app=paquetes.indexOf(nombre)
        return if(conTiempo(app) && (autorizado!=nombre || ahora>=limite)) app else -1
    }
    fun conTiempo(i:Int) = i==0 || i==1 || i==3
    fun retorno(i:Int):String {
        require(conTiempo(i))
        return ".Panel"+rutas[i]
    }
    fun restante(fin:Long, ahora:Long) = (fin-ahora).coerceAtLeast(0)
    val rutas=listOf("Netflix","Disney","Spotify","YouTube","Music","Retos","Lecturas")
    fun destino(nombre:String?):Int = rutas.indexOfFirst { nombre=="ar.familytv.piloto.Panel"+it }
}
