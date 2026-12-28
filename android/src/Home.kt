package ar.familytv.piloto

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.*
import android.media.*
import android.os.Bundle
import android.view.*
import org.json.JSONArray
import java.text.SimpleDateFormat
import java.util.*
import kotlin.math.*
import ar.familytv.piloto.Pagina.*

class Home : Activity() {
    val paquetes=Panel.paquetes
    val nombres=listOf("Netflix","Disney+","Spotify","YouTube","YouTube Music")
    val tipos=listOf("cambios","serie","reparto","orden","calendario","adivinanza","lectura","reading","writing")
    val nombresReto=listOf("Sumas y restas","Series","Repartos","Orden","Calendario","Adivinanzas","Lectura","Reading","Writing")
    val prefs by lazy { getSharedPreferences("familia", MODE_PRIVATE) }
    val disponibles=BooleanArray(5)
    val foco=Foco()
    private var editor:EditorReglas?=null
    private val reglas get()=Reglas.leer(prefs.getString("reglas.v1",null))
    private fun procesar(accion:EditorReglas.Accion){
        val e=editor ?: return
        when(accion){
            EditorReglas.Accion.SEGUIR -> vista.invalidate()
            EditorReglas.Accion.SALIR -> {editor=null;ir(ADULTO,4)}
            EditorReglas.Accion.GUARDAR -> {
                prefs.edit().putString("reglas.v1",e.borrador.codificar()).apply()
                editor=null
                ir(ADULTO,4,"Reglas guardadas en esta TV")
            }
        }
    }
    var pagina=INICIO
    var nivel=1
    var app=-1
    var tipo=0
    var id=0
    var previo=2
    var aviso=""
    var clave=""
    var ocupado=false
    var generacion=0
    @Volatile var escucha=0
    var grabando=false
    var permisoEnCurso=false
    var manosLibres=false
    lateinit var fichas:JSONArray
    lateinit var claves:JSONArray
    lateinit var vista:View
    private val ocio=Runnable { if(pagina==INICIO){ manosLibres=true; ir(GALERIA) } }
    private val reloj=object:Runnable {
        override fun run(){
            if(pagina==GALERIA) foco.pos=(foco.pos+1)%3
            if(pagina==INICIO||pagina==GALERIA) vista.invalidate()
            vista.postDelayed(this,45000)
        }
    }
    private fun leer(s:String)=assets.open(s+".json").bufferedReader().use { JSONArray(it.readText()) }
    override fun onCreate(b:Bundle?){
        super.onCreate(b)
        // El servidor es la única autoridad del PIN desde la versión 0.9.
        prefs.edit().remove("sal").remove("hash").remove("errores").remove("hasta").apply()
        nivel=prefs.getInt("nivel",1)
        fichas=leer("practica");claves=leer("correccion")
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        vista=object:View(this){
            override fun onDraw(c:Canvas){
                c.drawColor(0xff0c172c.toInt());val s=min(width/960f,height/540f)
                c.save();c.translate((width-960*s)/2,(height-540*s)/2);c.scale(s,s)
                Lienzo(c).dibujar();c.restore()
            }
        };setContentView(vista)
    }
    private var pendiente=true
    private var panel=-1
    override fun onNewIntent(nuevo:Intent){
        super.onNewIntent(nuevo)
        setIntent(nuevo)
        pendiente=true
    }
    private val identidad by lazy { Identidad(applicationContext) }
    private var solicitud:UUID?=null
    private fun abrirConTiempo(i:Int){
        val api=servidor ?: return
        val control=Tiempo.activo
        val destino=intento(i)
        if(destino==null || destino.component?.packageName!=paquetes[i]){
            inicio("Aplicación no disponible")
            return
        }
        if(control==null){
            inicio("Activá Family TV · Tiempo de video en Accesibilidad")
            return
        }
        val id=solicitud ?: UUID.randomUUID().also {solicitud=it}
        val ciclo=control.ciclo;val desde=android.os.SystemClock.elapsedRealtime()
        consultar({api.iniciar(id,paquetes[i])},{inicio("Sin autorización. Revisá la conexión, la sesión o el saldo.")}) { ms ->
            try {
                check(control===Tiempo.activo && ciclo==control.ciclo && app==i && ms>0)
                control.vigilar(api,id,desde+ms,i,paquetes[i])
                startActivity(destino)
            }catch(e:Exception){
                control.terminar(false)
                Thread {runCatching {api.cerrar(id)}}.start()
                inicio("No se pudo abrir "+nombres[i])
            }
        }
    }
    private var servidor:Servidor?=null
    private var remoto:Pair<UUID,org.json.JSONObject>?=null
    private var saldo=0
    private var reenvio:Int?=null
    private val perfiles=listOf("Luna","Sol","Estrella")
    private fun estado()=if(servidor==null) "Práctica local" else "Saldo: "+(saldo/60)+" min "+(saldo%60)+" s"

    private fun <T> consultar(tarea:()->T, error:()->Unit, listo:(T)->Unit){
        val turno=++generacion
        ocupado=true
        aviso="Consultando…"
        vista.invalidate()
        Thread {
            val resultado=runCatching(tarea)
            runOnUiThread {
                if(turno==generacion && !isFinishing && !isDestroyed){
                    ocupado=false
                    aviso=""
                    resultado.fold(listo,{error()})
                    vista.invalidate()
                }
            }
        }.start()
    }
    private fun elegir(i:Int){
        nivel=i+1
        val llave="perfil.$i"
        val uuid=prefs.getString(llave,null) ?: UUID.randomUUID().toString().also {
            prefs.edit().putString(llave,it).apply()
        }
        val api=Servidor(UUID.fromString(uuid),nivel,identidad)
        fun continuar(){
            inicio()
            if(panel>=0){foco.pos=panel;aceptar()}
        }
        consultar({api.conectar()},{servidor=null;continuar()}) { segundos ->
            servidor=api
            saldo=segundos
            continuar()
        }
    }
    private fun corregir(i:Int){
        val reto=remoto
        if(reto==null){
            val r=claves.getJSONArray(id)
            if(i==r.getInt(0)) ir(RESPUESTA) else {aviso=r.getString(1);vista.invalidate()}
            return
        }
        val api=servidor ?: return
        val opcion=reenvio ?: i
        reenvio=opcion
        consultar({api.responder(reto.first,opcion)}, {
            aviso="Sin confirmación. OK reintenta la misma respuesta. Atrás para salir."
        }) { (pista,segundos) ->
            reenvio=null
            if(pista==null){saldo=segundos;ir(RESPUESTA)} else aviso=pista
        }
    }
    private fun perfilesInicio(){
        salirAdulto()
        generacion++;ocupado=false;editor=null
        inicio();servidor=null;solicitud=null;remoto=null;reenvio=null;saldo=0
        ir(PERFIL,nivel.coerceIn(1,3)-1)
    }
    private fun entrarDesdePanel(){
        panel=Panel.destino(intent.component?.className)
        perfilesInicio()
    }
    override fun onResume(){
        super.onResume()
        for(i in 0..4) disponibles[i]=intento(i)!=null
        if(pendiente){pendiente=false;entrarDesdePanel()}
        vista.removeCallbacks(reloj);vista.postDelayed(reloj,45000);reiniciarEspera();vista.invalidate()
    }
    override fun onPause(){
        if(!permisoEnCurso) salirAdulto()
        escucha++;grabando=false;vista.removeCallbacks(ocio);vista.removeCallbacks(reloj)
        if(pagina==REGLAS) editor=null
        if(pagina==REGLAS||pagina==CLAVE||pagina==ADULTO||(pagina==MICRO && !permisoEnCurso)){generacion++;ocupado=false;clave="";pagina=INICIO;vista.contentDescription="Family TV";foco.pos=8;aviso=""}
        if(!permisoEnCurso){generacion++;ocupado=false;pendiente=true}
        super.onPause()
    }
    fun intento(i:Int):Intent?=packageManager.getLeanbackLaunchIntentForPackage(paquetes[i])?:packageManager.getLaunchIntentForPackage(paquetes[i])
    private fun reiniciarEspera(){vista.removeCallbacks(ocio);if(pagina==INICIO)vista.postDelayed(ocio,180000)}
    fun ir(destino:Pagina,pos:Int=0,mensaje:String=""){
        pagina=destino;foco.pos=pos;aviso=mensaje
        vista.contentDescription=when(destino){
            RETOS -> if(app in nombres.indices) "Elegí un reto para "+nombres[app] else "Retos · "+estado()
            LECTURA -> "Lectura"
            PREGUNTA -> if(tipo==6) "Comprensión lectora" else nombresReto[tipo]
            RESPUESTA -> "Reto superado · "+estado()
            PERFIL -> if(intent.getBooleanExtra("vinculacion",false))
                "Vinculación "+identidad.huella else "Elegí tu perfil"
            INICIO -> "Family TV · "+estado()
            else -> null
        }
        reiniciarEspera();vista.invalidate()
    }
    fun inicio(mensaje:String=""){escucha++;grabando=false;clave="";manosLibres=false;app=-1;ir(INICIO,previo,mensaje)}
    fun nuevo(t:Int){
        tipo=t
        solicitud=null;remoto=null;reenvio=null
        val api=servidor
        if(api!=null){
            consultar({api.nuevo(tipos[t])},{servidor=null;nuevo(t)}) {
                remoto=it
                ir(if(t==6) LECTURA else PREGUNTA)
            }
            return
        }
        if(t>=7){inicio("Inglés requiere conexión al servidor familiar");return}
        val candidatos=(0 until fichas.length()).filter { val f=fichas.getJSONObject(it); f.getInt("nivel")==nivel && f.getString("tipo")==tipos[t] }
        id=candidatos.filter { it!=id }.ifEmpty { candidatos }.random()
        ir(if(t==6) LECTURA else PREGUNTA)
    }
    fun abrir(){
        if(Panel.conTiempo(app) && servidor==null){perfilesInicio();return}
        val elegida=app
        if(reglas.limites[elegida]==0){inicio("Acceso bloqueado en Family TV");return}
        if(Panel.conTiempo(elegida)){abrirConTiempo(elegida);return}
        val intent=intento(elegida)
        inicio()
        if(intent==null){aviso="Aplicación no disponible";return}
        try { startActivity(intent);if(panel>=0) finish() } catch(e:RuntimeException){ aviso="No se pudo abrir la aplicación";vista.invalidate() }
    }
    fun aceptar(){
        val i=foco.pos
        when(pagina){
            INICIO->{previo=i;app=-1
                when(i){
                    in 0..4 -> if(reglas.limites[i]==0) inicio("Acceso bloqueado en Family TV")
                    else if(!disponibles[i]) inicio("Esta aplicación no está disponible") else { app=i;if(!Panel.conTiempo(i) || (servidor!=null && saldo>0)) abrir() else ir(RETOS,if(nivel==3) 7 else 0) }
                    5 -> ir(RETOS,if(nivel==3) 7 else 0)
                    6 -> nuevo(6)
                    7 -> { manosLibres=false;ir(GALERIA) }
                    8 -> ir(CLAVE,4)
                }
            }
            RETOS -> nuevo(i)
            LECTURA -> ir(PREGUNTA)
            PERFIL -> if(i==3) ir(CLAVE,4) else elegir(i)
            PREGUNTA -> corregir(i)
            RESPUESTA -> if(app>=0) abrir() else nuevo(tipo)
            GALERIA -> inicio()
            CLAVE -> tecla(i)
            REGLAS -> editor?.let { procesar(it.aceptar()) }
            ADULTO -> if(i>=5) videoAdulto(videos[i-5]) else if(i==4){editor=EditorReglas(reglas);ir(REGLAS)} else if(i==3) ir(MICRO) else {nivel=i+1;prefs.edit().putInt("nivel",nivel).apply();perfilesInicio()}
            MICRO -> if(!grabando) probar()
        }
    }
    @Deprecated("Compatibilidad con el control remoto")
    override fun onBackPressed(){
        if(ocupado){perfilesInicio();return}
        if(panel>=0 && (pagina==RETOS || pagina==RESPUESTA || (pagina==LECTURA && panel==6))){finish();return}
        if(pagina==PREGUNTA && reenvio!=null){perfilesInicio();return}
        if(pagina==LECTURA){ir(RETOS,6);return}
        when(pagina){
            PERFIL -> finish()
            ADULTO,CLAVE -> perfilesInicio()
            INICIO -> perfilesInicio()
            REGLAS -> editor?.let { procesar(it.atras()) }
            MICRO -> {escucha++;grabando=false;ir(ADULTO,3)}
            PREGUNTA -> if(tipo==6)ir(LECTURA) else ir(RETOS,tipo)
            else -> {generacion++;ocupado=false;inicio()}
        }
    }
    override fun onKeyDown(k:Int,e:KeyEvent):Boolean {
        val x=when(k){21->-1;22->1;else->0};val y=when(k){19->-1;20->1;else->0}
        val ok=k==KeyEvent.KEYCODE_DPAD_CENTER||k==KeyEvent.KEYCODE_ENTER||k==KeyEvent.KEYCODE_NUMPAD_ENTER
        if(x==0 && y==0 && !ok && !(pagina==CLAVE && k in 7..16)) return super.onKeyDown(k,e)
        if(ocupado || (pagina==PREGUNTA && reenvio!=null && !ok))return true
        reiniciarEspera()
        if(manosLibres && pagina==GALERIA){inicio();return true}
        if(pagina==REGLAS && (x!=0 || y!=0)){
            editor?.mover(x,y);vista.invalidate();return true
        }
        if(x!=0||y!=0){foco.mover(pagina,x,y);if(pagina==INICIO)aviso="";vista.invalidate()}
        else if(e.repeatCount==0){ if(ok) aceptar() else tecla(if(k==7)10 else k-8) }
        return true
    }
    private var pase:String?=null
    private val videos=listOf(0,1,3)
    private fun salirAdulto(){
        val anterior=pase
        pase=null
        Tiempo.activo?.cancelarAdulto(anterior)
    }
    private fun videoAdulto(i:Int){
        val token=pase ?: return perfilesInicio()
        val control=Tiempo.activo ?: return perfilesInicio()
        val destino=intento(i)
        if(destino==null || destino.component?.packageName!=paquetes[i]){
            aviso="Aplicación no disponible";vista.invalidate();return
        }
        try {
            control.lanzarAdulto(token,i)
            pase=null // El servicio conserva el pase durante la reproducción.
            startActivity(destino)
        }catch(e:Exception){
            control.cancelarAdulto(token)
            perfilesInicio()
        }
    }
    private fun tecla(i:Int){
        aviso=""
        if(i==9) clave=clave.dropLast(1)
        else if(i==11){
            if(clave.length!=6) aviso="Ingresá seis cifras" else validar()
        } else if(clave.length<6){clave+=if(i==10)"0" else (i+1).toString();if(clave.length==6)foco.pos=11}
        vista.invalidate()
    }
    private fun validar(){
        val entrada=clave
        clave=""
        val control=Tiempo.activo
        if(control==null){aviso="Activá Family TV en Accesibilidad";return}
        val ciclo=control.ciclo
        val api=Servidor(UUID(0L,0L),1,identidad)
        val desde=android.os.SystemClock.elapsedRealtime()
        consultar({api.verificar(entrada)},{ir(CLAVE,4,"No se pudo verificar. Revisá la conexión y la versión del servidor.")}) { r ->
            when(r.optString("estado")){
                "ok" -> {
                    val token=r.optString("sesion")
                    val segundos=r.optInt("segundos")
                    if(control !== Tiempo.activo || ciclo!=control.ciclo || token.length!=64 || segundos !in 1..10800){
                        perfilesInicio()
                    }else{
                        try {
                            control.autorizar(api,token,desde+segundos*1000L){
                                if(pase==token){pase=null;perfilesInicio()}
                            }
                            pase=token
                            val sugerido=videos.indexOf(panel)
                            ir(ADULTO,5+sugerido.coerceAtLeast(0),"Acceso por "+segundos/60+" min · Atrás para salir")
                        }catch(e:Exception){perfilesInicio()}
                    }
                }
                "pendiente" -> ir(CLAVE,4,"Creá el PIN desde Control parental en el panel web.")
                "bloqueado" -> ir(CLAVE,4,"Demasiados intentos. Esperá un minuto.")
                else -> ir(CLAVE,4,"PIN incorrecto")
            }
        }
    }
    private fun probar(){
        if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED){
            permisoEnCurso=true
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO),27);return
        }
        val turno=++escucha;grabando=true;aviso="Escuchando durante 3 segundos…";vista.invalidate()
        Thread {
            var rec:AudioRecord?=null
            val mensaje=try {
                val ch=AudioFormat.CHANNEL_IN_MONO;val fmt=AudioFormat.ENCODING_PCM_16BIT
                val tam=AudioRecord.getMinBufferSize(16000,ch,fmt);require(tam>0)
                val r=AudioRecord(MediaRecorder.AudioSource.MIC,16000,ch,fmt,max(8192,tam));rec=r
                r.startRecording();val buffer=ShortArray(1024);var pico=0;val fin=android.os.SystemClock.elapsedRealtime()+3000L
                while(turno==escucha && android.os.SystemClock.elapsedRealtime()<fin){
                    val n=r.read(buffer,0,buffer.size,AudioRecord.READ_NON_BLOCKING);require(n>=0)
                    for(j in 0 until n)pico=max(pico,abs(buffer[j].toInt()))
                    Thread.sleep(25)
                };buffer.fill(0)
                if(pico>240) "Hay señal de audio. Todavía no se verifica la lectura." else "Sin señal suficiente. Probá con otro micrófono."
            } catch(e:Exception){"No hay una entrada de audio disponible."} finally {rec?.release()}
            runOnUiThread { if(turno==escucha){grabando=false;aviso=mensaje;vista.invalidate()} }
        }.start()
    }
    override fun onRequestPermissionsResult(code:Int,permissions:Array<out String>,results:IntArray){
        super.onRequestPermissionsResult(code,permissions,results)
        if(code==27) permisoEnCurso=false
        if(code==27 && pagina==MICRO){aviso=if(results.firstOrNull()==0)"Permiso concedido. Pulsá OK para probar." else "No se concedió permiso. Podés seguir sin micrófono.";vista.invalidate()}
    }
    private fun Lienzo.dibujar(){
        val sel=foco.pos
        if(pagina==GALERIA){
            paisaje(sel);txt(listOf("Lago al atardecer","Luna de invierno","Bruma en el valle")[sel],47f,464f,29f,blanco,true)
            txt("Serie Horizontes   /   Family TV   ·   2026",48f,495f,16f,suave)
            txt("${sel+1} de 3     ‹  ›     OK para salir",681f,486f,16f,suave);return
        }
        if(pagina==INICIO)paisaje(0,true)
        forma(oro,48f,47f,63f,34f,78f,47f,78f,62f,48f,62f)
        forma(tinta,60f,45f,60f,57f,70f,51f)
        txt("Family TV",89f,58f,22f,blanco,true)
        if(pagina==INICIO){
            txt(SimpleDateFormat("HH:mm",Locale.ROOT).format(Date()),669f,56f,19f,blanco,true)
            boton(sel==8,752f,30f,160f,39f,"Nivel $nivel   ·   Adultos",16f)
            txt("¿Qué elegimos hoy?",46f,142f,37f,blanco,true)
            txt(perfiles[nivel-1]+" · "+estado()+" · Atrás para cambiar perfil",48f,174f,18f,suave)
            val fondos=listOf("16171D","092B58","1ED760","F6F7FA","22232F")
            for(i in 0..4){
                val x=floatArrayOf(48f,216f,384f,590f,758f)[i];val w=if(i==2)192f else 154f
                val h=if(i==2)119f else 96f;val y=274f-h/2;val cx=x+w/2
                if(sel==i) rect(x-5,y-5,w+10,h+10,oro,19f)
                rect(x,y,w,h,rgb(fondos[i]))
                when(i){
                    0 -> txt("NETFLIX",cx,282f,23f,rgb("F42A39"),true,true)
                    1 -> {txt("Disney+",cx,285f,25f,blanco,true,true);p.style=Paint.Style.STROKE;p.strokeWidth=2f;p.color=rgb("65D9FF");c.drawArc(cx-42,244f,cx+41,303f,207f,116f,false,p);p.style=Paint.Style.FILL}
                    2 -> {
                        circulo(cx-55,274f,19f,tinta);p.style=Paint.Style.STROKE;p.strokeCap=Paint.Cap.ROUND;p.color=rgb("1ED760")
                        for(j in 0..2){p.strokeWidth=3.1f-j*.4f;val y0=265f+j*5;c.drawArc(cx-72+j,y0,cx-38-j,y0+20f,224f,96f,false,p)}
                        p.style=Paint.Style.FILL;txt("Spotify",cx+22,283f,26f,tinta,true,true)
                    }
                    3 -> {rect(cx-62,263f,31f,22f,rgb("FA1023"),6f);forma(blanco,cx-50,268f,cx-50,280f,cx-40,274f);txt("YouTube",cx+17,281f,20f,tinta,true,true)}
                    4 -> {circulo(cx-44,274f,17f,rgb("F81430"));circulo(cx-44,274f,12f,blanco);circulo(cx-44,274f,11f,rgb("F81430"));forma(blanco,cx-47,268f,cx-47,280f,cx-38,274f);txt("Music",cx+13,282f,23f,blanco,true,true)}
                }
                if(!disponibles[i]){rect(x,y,w,h,0x7f07122b);txt("No disponible",cx,y+h+19,14f,suave,false,true)}
                else if(Panel.conTiempo(i))txt("Con tiempo",cx,y+h+19,14f,suave,false,true)
            }
            txt("PARA EXPLORAR",48f,387f,15f,suave,true)
            listOf("Retos","Lecturas","Galería").forEachIndexed { j,s ->
                val x=48f+j*292f;val f=j+5==sel;val ink=if(f)tinta else blanco
                rect(x,402f,280f,65f,if(f) oro else caja);val ac=if(f)tinta else listOf(oro,rgb("78E0CB"),rgb("CEB1FF"))[j]
                if(j==0)txt("+ ×",x+20f,442f,20f,ac,true)
                if(j==1){rect(x+19,424f,12f,20f,ac,2f);rect(x+33,424f,12f,20f,ac,2f)}
                if(j==2){circulo(x+39,427f,4f,ac);forma(ac,x+17,445f,x+28,427f,x+36,438f,x+40,434f,x+48,445f)}
                txt(s,x+61f,442f,22f,ink,true);txt("›",x+250f,442f,26f,ink)
            }
            txt(aviso.ifEmpty {"Flechas para moverte    ·    OK para elegir    ·    Atrás para cambiar perfil"},48f,506f,16f,if(aviso.isEmpty())suave else oro)
            return
        }
        if(pagina==REGLAS){editor?.let {panelReglas(it,nombres)};return}
        if(pagina!=PERFIL) txt(perfiles[nivel-1]+" · "+estado(),585f,55f,17f,suave)
        if(pagina==PERFIL){

            txt("Vinculación · "+identidad.huella,48f,472f,12f,suave)
            txt("¿Quién va a jugar?",48f,154f,38f,blanco,true)
            txt("Cada perfil tiene su nivel y sus propios minutos.",48f,196f,20f,suave)
            for(i in 0..2) boton(sel==i,48f+292*i,249f,280f,103f,perfiles[i]+" · "+listOf("7 años","6.º grado","3.º sec.")[i],20f)
            boton(sel==3,48f,362f,864f,44f,"Adultos · Ingresar PIN",19f)
            txt(aviso.ifEmpty {"OK para elegir · Sin conexión podés practicar sin sumar minutos"},48f,419f,18f,oro)
            return
        }
        val f=remoto?.second ?: fichas.getJSONObject(id)
        when(pagina){
            RETOS->{
                txt(if(app<0)"Elegí un desafío" else "Un reto para "+nombres[app],48f,135f,34f,blanco,true)
                txt(if(Panel.conTiempo(app))"El tiempo incluye pausas y menús. Requiere el servicio de tiempo." else "Elegí una categoría. Si te equivocás, te damos una pista.",48f,172f,18f,suave)
                for(i in 0..8) boton(sel==i,48f+i%3*292,196f+i/3*86,280f,74f,nombresReto[i],22f)

            }
            LECTURA->{
                txt("FÁBULAS DE ESOPO     /     VERSIÓN LIBRE",48f,111f,16f,oro,true)
                txt(f.getString("titulo"),48f,160f,33f,blanco,true)
                texto(f.getString("texto"),48f,190f,824f,186f,26f)
                boton(true,48f,395f,350f,59f,"Responder una pregunta")
            }
            PREGUNTA->{
                txt(nombresReto[tipo].uppercase(Locale.ROOT),48f,111f,17f,oro,true)
                texto(f.getString("pregunta"),48f,127f,853f,137f,25f)
                val opciones=f.getJSONArray("opciones")
                for(i in 0..2){val x=48f+i*292;val a=i==sel;rect(x,286f,280f,84f,if(a)oro else caja);txt("ABC"[i].toString(),x+18,334f,18f,if(a)tinta else suave,true);txt(opciones.getString(i),x+155,335f,22f,if(a)tinta else blanco,true,true,222f)}
                texto(aviso.ifEmpty {"Seleccioná una respuesta y presioná OK."},48f,397f,840f,70f,19f,if(aviso.isEmpty())suave else oro)
            }
            RESPUESTA->{
                txt("¡Muy bien!",48f,211f,46f,rgb("7DE3B9"),true)
                txt(if(Panel.conTiempo(app))"Tu sesión incluye pausas y menús." else "Encontraste la respuesta correcta.",48f,260f,23f)
                txt(if(remoto==null) "Práctica local · Sin crédito ni apertura de apps" else "Confirmado · "+estado(),48f,298f,18f,suave)
                boton(true,48f,321f,340f,63f,if(app>=0 && remoto==null) "Volver a perfiles" else when(app){-1->if(tipo==6)"Leer otra fábula" else "Probar otro reto";3->"Abrir YouTube";else->"Abrir "+nombres[app]})
            }
            CLAVE->{
                txt("Ingreso adulto",48f,180f,31f,blanco,true)
                txt("Usá el PIN del panel familiar.",48f,218f,19f,suave)
                txt("●  ".repeat(clave.length)+"○  ".repeat(6-clave.length),48f,287f,27f,oro)
                texto(aviso.ifEmpty {"Ingresá seis cifras y elegí OK."},48f,341f,415f,100f,19f,suave)
                val keys=listOf("1","2","3","4","5","6","7","8","9","Borrar","0","OK")
                for(i in 0..11)boton(sel==i,514f+i%3*134,113f+i/3*86,118f,72f,keys[i],21f)
            }
            ADULTO->{
                txt("Adultos",48f,128f,30f,blanco,true)
                txt("Video sin descontar minutos infantiles",48f,166f,19f,suave)
                for(i in videos.indices) boton(sel==5+i,48f+i*292,190f,280f,60f,nombres[videos[i]])
                txt("Configuración familiar",48f,286f,19f,suave)
                for(i in 0..2)boton(sel==i,48f+i*292,301f,280f,56f,"Nivel "+(i+1))
                boton(sel==3,48f,372f,420f,56f,"Probar entrada de audio")
                boton(sel==4,482f,372f,430f,56f,"Reglas de tiempo")
                txt(aviso,48f,477f,18f,rgb("7DE3B9"),true)
            }
            MICRO->{
                txt("Prueba de micrófono",48f,162f,34f,blanco,true)
                texto("Al presionar OK, la app comprobará el volumen durante tres segundos. No guarda ni envía audio. Hablá cuando veas el aviso.",48f,192f,818f,117f,22f)
                boton(true,48f,330f,320f,60f,if(grabando)"Escuchando…" else "Probar micrófono")
                texto(aviso,48f,407f,860f,63f,18f,oro)
            }
            else -> Unit
        }
        txt("‹   Atrás",48f,505f,17f,suave,true)
    }
}
