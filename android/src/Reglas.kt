package ar.familytv.piloto

// Los valores persistidos son minutos, salvo el aviso (segundos) y las opciones binarias.
data class Reglas(
    val limites: List<Int> = listOf(120,120,-1,60,-1),
    val premios: List<Int> = listOf(5,5,10,15,20),
    val sesion: List<Int> = listOf(0,30,0)
) {
    companion object {
        const val YOUTUBE = 3
        val actividades = listOf("Cálculo simple","Acertijo lógico","Problema matemático","Lectura en voz alta","Comprensión lectora")
        val opciones = listOf("Créditos","Aviso previo","Al agotar el crédito")
        val modos = listOf("Un reto por vez","Acumular")
        val finales = listOf("Nuevo reto","Inicio")
        fun dominio(grupo:Int, fila:Int):List<Int> = when(grupo) {
            0 -> if(fila == YOUTUBE) (0..60 step 5).toList() else (0..240 step 5).toList()+(-1)
            1 -> (1..60).toList()
            2 -> if(fila == 1) listOf(0,10,15,30,60) else listOf(0,1)
            else -> error("Sección desconocida")
        }
        fun leer(valor:String?):Reglas {
            if(valor==null) return Reglas()
            return runCatching {
                val v=valor.split(',').map { it.toInt() }
                require(v.size==13)
                Reglas(v.take(5),v.subList(5,10),v.drop(10))
            }.getOrElse { Reglas() }
        }
    }
    val grupos = listOf(limites,premios,sesion)
    init {
        require(grupos.map { it.size } == listOf(5,5,3))
        grupos.forEachIndexed { g, valores -> valores.forEachIndexed { i,v -> require(v in dominio(g,i)) } }
    }
    fun codificar()=grupos.flatten().joinToString(",")
    fun ajustar(g:Int,i:Int,paso:Int):Reglas {
        val valores=grupos[g].toMutableList()
        val rango=dominio(g,i)
        valores[i]=rango[(rango.indexOf(valores[i])+paso).coerceIn(rango.indices)]
        return when(g){0->copy(limites=valores);1->copy(premios=valores);else->copy(sesion=valores)}
    }
    fun etiqueta(g:Int,i:Int):String {
        val n=grupos[g][i]
        return when {
            g==2 && i==0 -> modos[n]
            g==2 && i==2 -> finales[n]
            g==2 -> if(n==0) "Sin aviso" else "$n s"
            n==-1 -> "Sin límite"
            n==0 -> "Bloqueada"
            else -> "$n min"
        }
    }
    fun premioPara(tipo:Int)=premios[listOf(0,2,2,1,1,1,4)[tipo]]
    fun simular(app:Int,actividad:Int,aciertos:Int,usados:Int):String {
        require(aciertos in 1..20 && usados in 0..240)
        val limite=limites[app]
        if(limite==0) return "Bloqueada en Family TV"
        if(limite<0) return "Sin límite de tiempo"
        if(usados>=limite) return "Se alcanzó el tope diario"
        val ganados=premios[actividad]*(if(sesion[0]==1) aciertos else 1)
        val tiempo=minOf(ganados,limite-usados)
        val fin=if(tiempo+usados==limite) "Tope diario" else finales[sesion[2]]
        val aviso=if(sesion[1] in 1 until tiempo*60) "  ·  Aviso "+sesion[1]+" s antes" else ""
        return "$tiempo min  ·  $fin$aviso"
    }
}

class EditorReglas(val original:Reglas) {
    var borrador=original
        private set
    var grupo=0
        private set
    var fila=-1
        private set
    var confirmar=false
        private set
    var descartar=false
        private set
    val ejemplo=mutableListOf(0,0,1,0)
    val cambio get()=original!=borrador
    val cantidad get()=when(grupo){3->4;4->0;else->borrador.grupos[grupo].size}
    enum class Accion { SEGUIR, GUARDAR, SALIR }
    fun mover(x:Int,y:Int) {
        if(confirmar){ if(x!=0) descartar=x>0;return }
        if(fila<0){
            grupo=(grupo+y).coerceIn(0,4)
            if(x>0 && cantidad>0) fila=0
        } else if(y!=0) fila=(fila+y).coerceIn(0,cantidad-1)
        else if(x!=0){
            if(grupo<3) borrador=borrador.ajustar(grupo,fila,x)
            else {
                val paso=if(fila==3) 5 else 1
                val rango=listOf(0..4,0..4,1..20,0..240)[fila]
                ejemplo[fila]=(ejemplo[fila]+paso*x).coerceIn(rango)
            }
        }
    }
    fun aceptar():Accion {
        if(confirmar){
            confirmar=false
            if(descartar) return Accion.SALIR
        } else if(grupo==4) return Accion.GUARDAR
        else fila=if(fila<0) 0 else -1
        return Accion.SEGUIR
    }
    fun atras():Accion {
        when {
            confirmar -> confirmar=false
            fila>=0 -> fila=-1
            cambio -> { confirmar=true;descartar=false }
            else -> return Accion.SALIR
        }
        return Accion.SEGUIR
    }
}
