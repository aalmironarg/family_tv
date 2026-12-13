import ar.familytv.piloto.*

fun main(){
    val f=Foco()
    check(f.pos==2)
    val tablas=mapOf(Pagina.INICIO to 9,Pagina.RETOS to 6,Pagina.CLAVE to 12,Pagina.PREGUNTA to 3,Pagina.GALERIA to 3,Pagina.ADULTO to 4)
    for((pag,n) in tablas){
        for(inicio in 0 until n){
            val vistos=mutableSetOf(inicio)
            repeat(n){
                for(origen in vistos.toList()) for((x,y) in listOf(0 to 1,0 to -1,1 to 0,-1 to 0)){
                    f.pos=origen;f.mover(pag,x,y);check(f.pos in 0 until n);vistos.add(f.pos)
                }
            }
            check(vistos.size==n)
        }
    }
    val sal=ByteArray(16){it.toByte()}
    val prueba=ByteArray(16){(it+1).toByte()}
    val a=Clave.derivar("246810",sal)
    check(a.contentEquals(Clave.derivar("246810",sal)))
    check(!a.contentEquals(Clave.derivar("246811",sal)))
    check(!a.contentEquals(Clave.derivar("246810",prueba)))
    check(runCatching { Clave.derivar("777",sal) }.isFailure)
    println("OK: navegación desde 37 posiciones en seis pantallas y pruebas de PIN sintético")
}
