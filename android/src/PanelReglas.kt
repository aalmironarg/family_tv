package ar.familytv.piloto

fun Lienzo.panelReglas(e:EditorReglas, apps:List<String>) {
    val r=e.borrador
    val verde=rgb("7DE3B9")
    val fondo=rgb("142540")
    val secciones=listOf("Aplicaciones","Premios","Sesión","Simular","Guardar cambios")
    txt("Reglas de tiempo",48f,110f,31f,blanco,true)
    txt(if(e.cambio) "Cambios sin guardar" else "Configuración local",785f,104f,17f,if(e.cambio)oro else suave,true,true,238f)
    if(e.confirmar){
        rect(48f,153f,864f,252f,fondo,22f)
        txt("¿Descartar los cambios?",480f,221f,30f,blanco,true,true)
        txt("Se conservarán las reglas anteriores.",480f,263f,20f,suave,false,true)
        boton(!e.descartar,160f,308f,309f,59f,"Seguir editando")
        boton(e.descartar,491f,308f,309f,59f,"Descartar")
        txt("← → Elegir      OK Confirmar      Atrás Cancelar",48f,501f,17f,suave)
        return
    }
    val g=e.grupo
    val editando=e.fila>=0
    for(i in secciones.indices){
        val y=137f+i*56f+if(i==4)14f else 0f
        val activo=g==i
        val foco=activo && !editando
        rect(48f,y,235f,49f,when{foco->oro;activo->caja;i==4->rgb("16443F");else->fondo},12f)
        val color=when { foco->tinta;activo || i==4->verde;else->blanco }
        txt(secciones[i],65f,y+31f,19f,color,true,false,186f)
        txt(if(i==4)"✓" else "›",261f,y+32f,22f,color,true,true)
    }
    if(g==4){
        rect(303f,137f,609f,286f,fondo,18f)
        txt("Resumen de la familia",326f,180f,24f,blanco,true)
        txt("YouTube compartido  ·  "+r.etiqueta(0,3),326f,224f,20f,verde,true)
        txt(r.etiqueta(2,0)+"  ·  "+r.etiqueta(2,2),326f,262f,19f,blanco)
        txt("Aviso previo  ·  "+r.etiqueta(2,1),326f,300f,19f,suave)
        texto("OK guarda las reglas en esta TV. Bloquear una app impide abrirla desde Family TV.",326f,329f,548f,80f,18f,suave)
    } else {
        val titulos=when(g){
            0->apps
            1->Reglas.actividades
            2->Reglas.opciones
            else->listOf("Aplicación","Actividad","Aciertos","Uso de hoy")
        }
        val (app,reto,n,uso)=e.ejemplo
        val muestra=listOf(apps[app],Reglas.actividades[reto],n.toString(),"$uso min")
        for(i in titulos.indices){
            val y=137f+i*53f
            val foco=e.fila==i
            val valor=if(g==3) muestra[i] else r.etiqueta(g,i)
            rect(303f,y,609f,47f,if(foco)oro else fondo,12f)
            txt(titulos[i],321f,y+30f,19f,if(foco)tinta else blanco,true,false,289f)
            txt(if(foco) "‹    $valor    ›" else valor,760f,y+30f,19f,if(foco)tinta else verde,true,true,276f)
        }
        if(g==2){
            val ejemplo=r.simular(0,0,3,0)
            txt("Ejemplo  ·  Netflix con 3 cálculos correctos",307f,337f,18f,suave,true)
            txt(ejemplo,307f,378f,21f,verde,true,false,598f)
        }
        if(g==3) txt(r.simular(app,reto,n,uso),305f,382f,21f,verde,true,false,604f)
        val detalle=when(g){
            0->if(e.fila==3 || e.fila==-1) "YouTube comparte hasta 60 min diarios entre todos." else "0 bloquea la app aquí. Sin límite conserva el reto inicial."
            1->if(e.fila==3) "La validación por voz todavía está en desarrollo." else "Minutos por acierto. Los errores no restan tiempo."
            2->"Al llegar al límite diario, el tope tiene prioridad."
            else->if(r.sesion[0]==0) "Un reto por vez cuenta solo el último acierto." else "Se suman los premios hasta alcanzar el tope diario."
        }
        txt(detalle,305f,422f,17f,suave,false,false,604f)
    }
    txt("Simulación de tiempos  ·  Family TV todavía no interrumpe la reproducción.",48f,462f,17f,oro,true,false,860f)
    val ayuda=when{editando->"↑ ↓ Elegir fila      ← → Cambiar valor      OK o Atrás Volver al menú";g==4->"↑ ↓ Sección      OK Guardar      Atrás Salir";else->"↑ ↓ Sección      OK Editar      Atrás Salir"}
    txt(ayuda,48f,502f,17f,suave,true)
}
