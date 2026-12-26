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

def topes(ahora,horas=None):
    from datetime import timedelta
    inicio,fin,total,yt=(horas or HORAS)['fin' if ahora.weekday()>=5 else 'semana']
    total,yt=total*60,yt*60
    corte=datetime.combine(ahora.date(),time.min,ahora.tzinfo)+timedelta(hours=fin)
    return total,yt,max(0,int((corte-ahora).total_seconds())) if ahora.hour>=inicio else 0

def disponible(db,perfil,ahora,app,ganado,uso,horas=None):
    total,yt,hasta=topes(ahora,horas)
    s=min(ganado-uso,total-uso,hasta,3600)
    if app==YT:
        filas=db.execute('SELECT perfil,sum(ceil(extract(epoch FROM fin-inicio))) AS s FROM sesiones WHERE dia=%s AND app=%s AND fin IS NOT NULL GROUP BY perfil',(ahora.date(),YT)).fetchall()
        consumos={x['perfil']:int(x['s']) for x in filas}
        s=min(s,yt-consumos.get(perfil,0),3600-sum(consumos.values()))
    return max(0,s)

HORAS={'semana':[17,21,60,30],'fin':[9,22,90,45]}

def validar(datos):
    if not isinstance(datos,dict) or set(datos)!={'premios','horas'}:
        raise ValueError
    premios,horas=datos['premios'],datos['horas']
    if not isinstance(premios,dict) or premios.keys()!=PREMIOS.keys() or any(type(x)!=int or not 0<=x<=60 for x in premios.values()):
        raise ValueError
    if not isinstance(horas,dict) or horas.keys()!=HORAS.keys():
        raise ValueError
    for fila in horas.values():
        if not isinstance(fila,list) or len(fila)!=4 or any(type(x)!=int for x in fila):
            raise ValueError
        a,b,t,y=fila
        if not (0<=a<b<=24 and 0<=y<=min(60,t) and t<=90):
            raise ValueError
    return datos

def reglas(db,premios):
    fila=db.execute('SELECT datos FROM panel_config WHERE id=1').fetchone()
    return fila['datos'] if fila else {'premios':premios,'horas':HORAS}
