import json
from pathlib import Path
from datetime import datetime, time

YT='com.google.android.youtube.tv'
PREMIOS=dict(calculo=5,logica=5,problema=10,comprension=10,clasico=15,especial=15,reading=10,writing=10)
TIPOS=dict(cambios='calculo',reparto='problema',serie='logica',orden='logica',adivinanza='logica',calendario='logica',lectura='comprension',reading='reading',writing='writing')

def cargar(ruta):
    premios=json.loads(Path(ruta).read_text('utf-8-sig')) if ruta else PREMIOS.copy()
    if not isinstance(premios,dict) or premios.keys()!=PREMIOS.keys() or any(type(m)!=int or not 0<=m<=60 for m in premios.values()):
        raise ValueError('Configuración de premios inválida')
    return premios

def topes(ahora):
    inicio,fin,total,yt=(9,22,5400,2700) if ahora.weekday()>=5 else (17,21,3600,1800)
    corte=datetime.combine(ahora.date(),time(fin),ahora.tzinfo)
    return total,yt,max(0,int((corte-ahora).total_seconds())) if ahora.hour>=inicio else 0

def disponible(db,perfil,ahora,app,ganado,uso):
    total,yt,hasta=topes(ahora)
    s=min(ganado-uso,total-uso,hasta,3600)
    if app==YT:
        filas=db.execute('SELECT perfil,sum(ceil(extract(epoch FROM fin-inicio))) AS s FROM sesiones WHERE dia=%s AND app=%s AND fin IS NOT NULL GROUP BY perfil',(ahora.date(),YT)).fetchall()
        consumos={x['perfil']:int(x['s']) for x in filas}
        s=min(s,yt-consumos.get(perfil,0),3600-sum(consumos.values()))
    return max(0,s)
