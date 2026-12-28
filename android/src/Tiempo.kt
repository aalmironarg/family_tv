package ar.familytv.piloto

import android.accessibilityservice.AccessibilityService
import android.view.accessibility.AccessibilityEvent
import android.content.Intent
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import java.util.UUID

import android.content.*
import android.os.PowerManager
class Tiempo:AccessibilityService(){
    companion object { var activo:Tiempo?=null; private set }
    private val reloj=Handler(Looper.getMainLooper())
    private var cierre:(()->Unit)?=null
    private var dentro=false
    private lateinit var objetivo:String
    private lateinit var retorno:String
    private var limite=0L
    private val vencer=Runnable { terminar(true) }
    private val entrada=Runnable { if(!dentro) terminar(true) }
    private val salida=Runnable { if(!dentro) terminar(false) }
    var ciclo=0L
        private set
    private var registrado=false
    private fun encendida()=getSystemService(PowerManager::class.java).isInteractive
    private fun inicioTV(){
        val i=Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME)
            .setClassName("com.spocky.projengmenu","com.spocky.projengmenu.ui.home.MainActivity")
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED)
        runCatching { startActivity(i) }.onFailure { performGlobalAction(GLOBAL_ACTION_HOME) }
    }
    private fun reiniciar(inicio:Boolean){
        ciclo++
        reloj.removeCallbacksAndMessages(null)
        terminar(false)
        if(inicio && encendida()) inicioTV()
    }
    private val pantalla=object:BroadcastReceiver(){
        override fun onReceive(context:Context,intent:Intent){
            reiniciar(intent.action==Intent.ACTION_SCREEN_ON)
        }
    }
    override fun onServiceConnected(){
        if(!registrado){
            val filtro=IntentFilter(Intent.ACTION_SCREEN_OFF).apply {addAction(Intent.ACTION_SCREEN_ON)}
            registerReceiver(pantalla,filtro)
            registrado=true
        }
        activo=this
        reiniciar(true)
    }
    fun vigilar(api:Servidor, id:UUID, fin:Long, app:Int, paquete:String){
        check(encendida() && cierre==null && fin>SystemClock.elapsedRealtime() && Panel.paquetes[app]==paquete)
        reloj.removeCallbacksAndMessages(null)
        retorno=Panel.retorno(app)
        objetivo=paquete
        limite=fin
        cierre={Thread { runCatching {api.cerrar(id)} }.start()}
        reloj.postDelayed(entrada,12000)
        programar()
    }
    // Sesión adulta independiente del saldo de cada perfil.
    private var adulto:String?=null
    fun autorizar(api:Servidor,token:String,fin:Long,alCerrar:()->Unit){
        check(encendida() && fin>SystemClock.elapsedRealtime())
        terminar(false)
        reloj.removeCallbacksAndMessages(null)
        objetivo=packageName
        retorno=".Home"
        limite=fin
        adulto=token
        cierre={
            adulto=null
            alCerrar()
            Thread { runCatching {api.vigente(token,true)} }.start()
        }
        programar()
        val comprobar=object:Runnable{
            override fun run(){
                if(adulto!=token)return
                Thread {
                    val activo=runCatching {api.vigente(token)}.getOrDefault(false)
                    reloj.post {
                        if(adulto==token){
                            if(activo) reloj.postDelayed(this,5000) else terminar(true)
                        }
                    }
                }.start()
            }
        }
        reloj.postDelayed(comprobar,5000)
    }
    fun lanzarAdulto(token:String,i:Int){
        check(adulto==token && encendida() && SystemClock.elapsedRealtime()<limite)
        retorno=Panel.retorno(i)
        objetivo=Panel.paquetes[i]
        dentro=false
        reloj.removeCallbacks(salida)
        reloj.postDelayed(entrada,12000)
    }
    fun cancelarAdulto(token:String?){
        if(token!=null && token==adulto) terminar(false)
    }
    private fun programar(){
        reloj.removeCallbacks(vencer)
        reloj.postDelayed(vencer,Panel.restante(limite,SystemClock.elapsedRealtime()))
    }
    override fun onAccessibilityEvent(e:AccessibilityEvent){
        val nombre=e.packageName?.toString() ?: return
        if(!encendida()) return
        if(nombre=="com.google.android.apps.tv.launcherx" && e.className?.toString()?.endsWith("HomeActivity")==true){
            terminar(false)
            inicioTV()
            return
        }
        val bloqueo=Panel.bloquear(nombre,if(cierre!=null) objetivo else null,limite,SystemClock.elapsedRealtime())
        if(bloqueo>=0){
            terminar(false)
            redirigir(Panel.retorno(bloqueo))
            return
        }
        if(cierre==null) return
        if(adulto!=null && objetivo==packageName)return
        if(nombre==objetivo){
            dentro=true
            reloj.removeCallbacks(entrada);reloj.removeCallbacks(salida);programar()
        } else if(dentro && nombre!="com.android.systemui" && nombre!="android"){
            dentro=false
            reloj.postDelayed(salida,1200)
        }
    }
    fun terminar(volver:Boolean){
        val avisar=cierre ?: return
        reloj.removeCallbacksAndMessages(null)
        cierre=null;dentro=false;avisar()
        if(volver) redirigir(retorno)
    }
    private fun redirigir(ruta:String){
        reloj.removeCallbacksAndMessages(null)
        if(!encendida()) return
        inicioTV()
        val i=Intent().setClassName(packageName,packageName+ruta)
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
        reloj.postDelayed({if(encendida() && cierre==null) runCatching {startActivity(i)}},350)
    }
    override fun onInterrupt(){terminar(true)}
    override fun onDestroy(){
        reiniciar(cierre!=null)
        if(registrado) unregisterReceiver(pantalla)
        if(activo===this) activo=null
        super.onDestroy()
    }
}
