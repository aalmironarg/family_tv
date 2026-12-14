package ar.familytv.piloto

import android.accessibilityservice.AccessibilityService
import android.view.accessibility.AccessibilityEvent
import android.content.Intent
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import java.util.UUID

// Sólo observa cambios de ventana mientras hay una sesión solicitada.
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
    override fun onServiceConnected(){activo=this}
    fun vigilar(api:Servidor, id:UUID, fin:Long, app:Int, paquete:String){
        check(cierre==null && fin>SystemClock.elapsedRealtime())
        retorno=Panel.retorno(app)
        objetivo=paquete
        limite=fin
        cierre={Thread { runCatching {api.cerrar(id)} }.start()}
        reloj.postDelayed(entrada,12000)
        programar()
    }
    private fun programar(){
        reloj.removeCallbacks(vencer)
        reloj.postDelayed(vencer,Panel.restante(limite,SystemClock.elapsedRealtime()))
    }
    override fun onAccessibilityEvent(e:AccessibilityEvent){
        if(cierre==null) return
        val nombre=e.packageName?.toString() ?: return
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
        if(volver){
            performGlobalAction(GLOBAL_ACTION_HOME)
            val i=Intent().setClassName(packageName,packageName+retorno)
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
            reloj.postDelayed({runCatching {startActivity(i)}},350)
        }
    }
    override fun onInterrupt(){terminar(true)}
    override fun onDestroy(){terminar(true);if(activo===this) activo=null;super.onDestroy()}
}
