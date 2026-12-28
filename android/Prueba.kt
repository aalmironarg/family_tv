import ar.familytv.piloto.*

fun main(){
    for ((i,p) in Panel.paquetes.withIndex()) {
        val corte=if(i in listOf(0,1,3)) i else -1
        check(Panel.bloquear(p,null,100,1)==corte)
        check(Panel.bloquear(p,p,100,99)==-1)
        check(Panel.bloquear(p,p,100,100)==corte)
        check(Panel.bloquear(p,"otra",100,1)==corte)
    }
    check(Panel.bloquear("com.android.tv.settings",null,0,1)==-1)
    check(Panel.rutas.indices.filter(Panel::conTiempo)==listOf(0,1,3))
    check(Panel.retorno(0)==".PanelNetflix")
    check(Panel.retorno(3)==".PanelYouTube")
    check(runCatching { Panel.retorno(2) }.isFailure)
    val fin=1000L+300000L
    check(Panel.restante(fin,1000L)==300000L)
    check(Panel.restante(fin,fin-1)==1L)
    check(Panel.restante(fin,fin)==0L && Panel.restante(fin,fin+1)==0L)
    probarReglas()
    for((i,ruta) in Panel.rutas.withIndex()) check(Panel.destino("ar.familytv.piloto.Panel"+ruta)==i)
    for(x in listOf(null,"ar.familytv.piloto.Home","otra.PanelNetflix","ar.familytv.piloto.PanelAdultos")) check(Panel.destino(x)==-1)
    val f=Foco()
    check(f.pos==2)
    val tablas=mapOf(Pagina.PERFIL to 4,Pagina.INICIO to 9,Pagina.RETOS to 9,Pagina.CLAVE to 12,Pagina.PREGUNTA to 3,Pagina.GALERIA to 3,Pagina.ADULTO to 8)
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
    println("OK: navegación desde ${tablas.values.sum()} posiciones en ${tablas.size} pantallas y pruebas de PIN sintético")
}

fun probarReglas(){
    val r=Reglas()
    check(r==Reglas.leer(null))
    check(r==Reglas.leer("datos inválidos"))
    check(r==Reglas.leer("120,120,-1,65,-1,5,5,10,15,20,0,30,0"))
    check((0..6).map { r.premioPara(it) } == listOf(5,10,10,5,5,5,20))
    check(r.simular(0,0,3,0).startsWith("5 min"))
    val acum=r.ajustar(2,0,1)
    check(acum.simular(0,0,3,0).startsWith("15 min"))
    check(acum.simular(3,2,3,55).startsWith("5 min  ·  Tope diario"))
    check(acum.simular(3,2,3,60).contains("alcanzó"))
    check(acum.simular(3,2,3,200).contains("alcanzó"))
    check(acum.simular(2,0,1,0).startsWith("Sin límite"))
    check(r.ajustar(0,0,-24).simular(0,2,1,0).startsWith("Bloqueada"))
    check(!r.ajustar(2,1,-3).simular(0,0,1,0).contains("Aviso"))
    check(r.ajustar(2,2,1).simular(0,0,1,0).contains("Inicio"))
    for(g in 0..2) for(i in r.grupos[g].indices){
        val dominio=Reglas.dominio(g,i)
        var estado=r.ajustar(g,i,-100)
        for(v in dominio){
            check(estado.grupos[g][i]==v)
            check(Reglas.leer(estado.codificar())==estado)
            check(estado.etiqueta(g,i).isNotBlank())
            estado=estado.ajustar(g,i,1)
        }
        check(estado.grupos[g][i]==dominio.last())
    }
    val e=EditorReglas(r)
    for(n in listOf(5,5,3,4)){
        e.aceptar();check(e.fila==0 && e.cantidad==n)
        repeat(n){e.mover(0,1)};check(e.fila==n-1)
        repeat(n){e.mover(0,-1)};check(e.fila==0)
        e.mover(-1,0);e.atras();check(e.fila==-1)
        e.mover(0,1)
    }
    check(e.grupo==4 && e.cambio && e.original==r && r.limites[0]==120)
    check(e.aceptar()==EditorReglas.Accion.GUARDAR)
    check(e.atras()==EditorReglas.Accion.SEGUIR && e.confirmar && !e.descartar)
    e.aceptar();check(!e.confirmar && e.cambio)
    e.atras();e.mover(1,0);check(e.aceptar()==EditorReglas.Accion.SALIR)
    val limpio=EditorReglas(r)
    repeat(3){limpio.mover(0,1)};limpio.aceptar()
    repeat(4){repeat(55){limpio.mover(1,0)};limpio.mover(0,1)}
    check(limpio.ejemplo==listOf(4,4,20,240) && !limpio.cambio)
    limpio.atras();check(limpio.atras()==EditorReglas.Accion.SALIR)
    println("OK reglas: límites, premios, simulador, navegación, serialización y descarte")
}
