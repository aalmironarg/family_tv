package ar.familytv.piloto

import android.graphics.*
import kotlin.math.*

class Lienzo(val c: Canvas) {
    val p=Paint(Paint.ANTI_ALIAS_FLAG)
    val tinta=0xff0c172c.toInt()
    val blanco=0xfff5f5f1.toInt()
    val suave=0xffbdcbe1.toInt()
    val oro=0xffffcc71.toInt()
    val caja=0xff213452.toInt()
    fun rgb(hex: String)=Color.parseColor("#"+hex)
    fun rect(x:Float,y:Float,w:Float,h:Float,color:Int,r:Float=15f) {
        p.color=color; c.drawRoundRect(x,y,x+w,y+h,r,r,p)
    }
    fun circulo(x:Float,y:Float,r:Float,color:Int) {p.color=color;c.drawCircle(x,y,r,p)}
    fun forma(color:Int,vararg xy:Float) {
        val path=Path();path.moveTo(xy[0],xy[1]);for(i in 2 until xy.size step 2) path.lineTo(xy[i],xy[i+1])
        path.close();p.color=color;c.drawPath(path,p)
    }
    fun txt(s:String,x:Float,y:Float,size:Float=18f,color:Int=blanco,bold:Boolean=false,center:Boolean=false,maxW:Float=880f) {
        p.typeface=if(bold) Typeface.DEFAULT_BOLD else Typeface.DEFAULT
        p.textSize=size;p.color=color
        p.textAlign=if(center) Paint.Align.CENTER else Paint.Align.LEFT
        val w=p.measureText(s);if(w>maxW) p.textSize*=maxW/w
        c.drawText(s,x,y,p)
    }
    fun texto(s:String,x:Float,y:Float,w:Float,h:Float,size:Float=24f,color:Int=blanco) {
        var tam=size
        p.typeface=Typeface.DEFAULT
        val lineas=mutableListOf<String>()
        do {
            p.textSize=tam;lineas.clear();var l=""
            for(a in s.split(' ')) {
                val sig=if(l.isEmpty()) a else "$l $a"
                if(p.measureText(sig)>w && l.isNotEmpty()) { lineas.add(l);l=a } else l=sig
            }
            lineas.add(l)
            if(lineas.size*tam*1.23f<=h || tam<=13) break
            tam-=1f
        } while(true)
        lineas.forEachIndexed {i,l->txt(l,x,y+tam+i*tam*1.23f,tam,color,maxW=w)}
    }
    fun boton(f:Boolean,x:Float,y:Float,w:Float,h:Float,s:String,size:Float=19f) {
        rect(x,y,w,h,if(f) oro else caja,14f)
        txt(s,x+w/2,y+h/2+size*.34f,size,if(f)tinta else blanco,true,true,w-22f)
    }
    fun paisaje(tema:Int,portada:Boolean=false) {
        val cielo=arrayOf("111B3D","251946","072E41")[tema]
        val agua=arrayOf("39678D","884F6F","167479")[tema]
        val luz=arrayOf("FFA878","F4A0A2","75D4B4")[tema]
        val sol=arrayOf("FFDA91","FFF1CD","D9FFC9")[tema]
        val h=if(portada) 265f else 540f
        c.save();c.scale(1f,h/540f)
        p.shader=LinearGradient(0f,0f,0f,540f,intArrayOf(rgb(cielo),rgb(agua),rgb(luz),rgb(agua),tinta),floatArrayOf(0f,.38f,.59f,.605f,1f),Shader.TileMode.CLAMP)
        c.drawRect(0f,0f,960f,540f,p);p.shader=null
        for(i in 0..54) circulo(((i*179+41)%961).toFloat(),((i*i*47+19)%237).toFloat(),if(i%6==0) 1.9f else 1f,0x88ffffff.toInt())
        val sx=if(portada) 734f else floatArrayOf(654f,327f,529f)[tema]
        val sy=if(portada) 205f else 198f
        c.save();c.translate(sx,sy);c.scale(1f,540f/h)
        p.shader=RadialGradient(0f,0f,128f,0x46ffcf85,0x00ffcf85,Shader.TileMode.CLAMP)
        c.drawCircle(0f,0f,128f,p);p.shader=null;circulo(0f,0f,if(portada) 37f else 64f,rgb(sol));c.restore()
        for(k in 0..2) {
            val path=Path();path.moveTo(0f,330f)
            for(x in 0..960 step 4) {
                val d=abs(x-sx)
                val y=314f-min(1f,d/230f)*(119f-k*39f+33f*sin(.018*x+tema*4+k*8).toFloat()+15f*cos(x*.046+k*3.0).toFloat()+6f*sin(x*.105).toFloat())
                path.lineTo(x.toFloat(),y+k*5f)
            }
            path.lineTo(960f,330f);path.close();p.color=intArrayOf(0x77716b90,0xab263e65.toInt(),0xff122e47.toInt())[k];c.drawPath(path,p)
        }
        for(i in 0..42) {
            val w=5f+(i*53)%79; val x=sx+(i*67%85)-42
            rect(x-w/2,331f+4f*i,w,1.6f,if(i<20)0x70ffe0a2 else 0x23ffe8c9)
        }
        for(i in 0..56) {
            val x=(i*139%965).toFloat(); if(abs(x-sx)<170f)continue
            val b=331f+abs(x-sx)*.12f; val a=16f+i*i%71
            forma(tinta,x-16f,b,x,b-a,x+16f,b)
        }
        forma(tinta,0f,318f,160f,360f,400f,461f,0f,540f)
        forma(tinta,960f,328f,829f,402f,569f,490f,960f,540f)
        if(portada){
            p.shader=LinearGradient(0f,0f,676f,0f,tinta,0x000c172c,Shader.TileMode.CLAMP);c.drawRect(0f,0f,960f,540f,p)
        }
        p.shader=LinearGradient(0f,if(portada) 300f else 410f,0f,540f,0x000c172c,tinta,Shader.TileMode.CLAMP);c.drawRect(0f,0f,960f,540f,p);p.shader=null;c.restore()
    }
}
