"""API experimental para un hogar. Sin autenticación, solo pruebas locales."""
from contextlib import contextmanager
from datetime import date, datetime, timedelta, time, timezone
from math import ceil
from pathlib import Path
from secrets import randbits
from typing import Literal
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
import psycopg
from psycopg.rows import dict_row

from familytv import logica, motor, ingles
from backend import familia

ZONA = ZoneInfo('America/Argentina/Cordoba')


class Entrada(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Perfil(Entrada):
    nivel: int = Field(ge=1, le=3, strict=True)


class Pedido(Entrada):
    tipo: Literal['serie', 'reparto', 'cambios', 'orden', 'calendario', 'adivinanza', 'lectura', 'reading', 'writing']


class Respuesta(Entrada):
    opcion: Literal['A', 'B', 'C']


class Inicio(Entrada):
    solicitud: UUID
    app: Literal['com.netflix.ninja','com.disney.disneyplus','com.google.android.youtube.tv'] = familia.YT


class Alta(Entrada):
    perfil: UUID
    nivel: int


class Ficha(Entrada):
    tipo: str
    nivel: int
    consigna: str
    opciones: dict[Literal['A', 'B', 'C'], int | str]


class Lectura(Ficha):
    titulo: str
    texto: str


class Desafio(Entrada):
    reto: UUID
    ficha: Lectura | Ficha


class Resultado(Entrada):
    correcta: bool
    pista: str | None
    credito_s: int


class Saldo(Entrada):
    dia: date
    limite_s: int
    ganado_s: int
    usado_s: int
    disponible_s: int
    en_uso: bool


class Sesion(Entrada):
    sesion: UUID
    vence: datetime
    restante_ms: int


class Cierre(Entrada):
    sesion: UUID
    fin: datetime


def migrar(dsn):
    with psycopg.connect(dsn) as db:
        db.execute(Path(__file__).with_name('001_inicial.sql').read_text('utf8'))
        db.execute(Path(__file__).with_name('002_familia.sql').read_text('utf8'))
        db.execute(Path(__file__).with_name('004_adultos.sql').read_text('utf8'))
        db.execute(Path(__file__).with_name('003_panel.sql').read_text('utf8'))


def cerrar(db, sesion, ahora):
    fin = max(sesion['inicio'], min(ahora, sesion['vence']))
    segundos = ceil((fin - sesion['inicio']).total_seconds())
    db.execute('UPDATE sesiones SET fin=%s WHERE id=%s', (fin, sesion['id']))
    db.execute('UPDATE dias SET usado=usado+%s WHERE dia=%s', (segundos, sesion['dia']))
    return fin


def crear_app(dsn, *, premio=300, limite=3600, reloj=None, premios=None):
    if type(premio) is not int or type(limite) is not int or not 1 <= premio <= limite <= 3600:
        raise ValueError('Premio y límite inválidos, expresados en segundos')
    familiar = premios is not None
    app = FastAPI(title='Family TV · laboratorio', version='0.1.0')

    @contextmanager
    def turno(perfil):
        with psycopg.connect(dsn, row_factory=dict_row) as db:
            # Un hogar por instalación. Serializar cambios incluso al cruzar medianoche.
            db.execute('SELECT pg_advisory_xact_lock(7600541)')
            fila = db.execute('SELECT nivel FROM perfiles WHERE id=%s', (perfil,)).fetchone()
            if not fila:
                raise HTTPException(404, 'Perfil desconocido')
            ahora = (reloj() if reloj else datetime.now(timezone.utc)).astimezone(ZONA)
            dia = ahora.date()
            db.execute('INSERT INTO dias(dia,limite) VALUES (%s,%s) ON CONFLICT DO NOTHING',
                       (dia, limite))
            if familiar:
                db.execute("UPDATE dias SET limite=16200 WHERE dia=%s AND limite<16200",(dia,))
            activa = db.execute('SELECT * FROM sesiones WHERE fin IS NULL ORDER BY dia DESC LIMIT 1').fetchone()
            if activa and activa['vence'] <= ahora:
                cerrar(db, activa, ahora)
                activa = None
            yield db, ahora, fila['nivel'], activa

    def cuenta(db, perfil, ahora, activa):
        args = (perfil, ahora.date())
        ganado = db.execute('SELECT COALESCE(sum(credito),0) AS total FROM retos WHERE perfil=%s AND dia=%s', args).fetchone()['total']
        uso = db.execute('SELECT COALESCE(sum(ceil(extract(epoch FROM fin-inicio))),0) AS total FROM sesiones WHERE perfil=%s AND dia=%s AND fin IS NOT NULL', args).fetchone()['total']
        if activa and activa['perfil'] == perfil:
            uso += max(0, ceil((ahora - activa['inicio']).total_seconds()))
        return ganado, int(uso)

    @app.put('/perfiles/{perfil}')
    def vincular(perfil: UUID, datos: Perfil) -> Alta:
        with psycopg.connect(dsn) as db:
            db.execute('INSERT INTO perfiles VALUES (%s,%s) ON CONFLICT DO NOTHING', (perfil, datos.nivel))
            nivel = db.execute('SELECT nivel FROM perfiles WHERE id=%s', (perfil,)).fetchone()[0]
            if nivel != datos.nivel:
                raise HTTPException(409, 'Nivel incompatible')
        return {'perfil': perfil, 'nivel': nivel}

    @app.post('/perfiles', status_code=201)
    def alta(datos: Perfil) -> Alta:
        perfil = uuid4()
        with psycopg.connect(dsn) as db:
            db.execute('INSERT INTO perfiles VALUES (%s,%s)', (perfil, datos.nivel))
        return {'perfil': perfil, 'nivel': datos.nivel}

    @app.post('/perfiles/{perfil}/retos', status_code=201)
    def nuevo(perfil: UUID, pedido: Pedido) -> Desafio:
        with turno(perfil) as (db, ahora, nivel, _):
            if pedido.tipo == 'lectura':
                import json
                from secrets import choice
                ruta = Path(__file__).resolve().parents[1] / 'ejemplos' / 'lecturas.json'
                f = choice([x for x in json.loads(ruta.read_text('utf8')) if x['nivel'] == nivel])
                letra, pista = 'ABC'[f['correcta']], f['pista']
                publica = dict(tipo='lectura', nivel=nivel, titulo=f['titulo'], texto=f['texto'],
                               consigna=f['pregunta'], opciones=dict(zip('ABC', f['opciones'])))
            else:
                fuente = ingles if pedido.tipo in ("reading","writing") else motor if pedido.tipo in ('serie', 'reparto', 'cambios') else logica
                reto = fuente.generar(pedido.tipo, nivel, randbits(64))
                correcciones = {k: reto.corregir(k) for k in 'ABC'}
                letra, = [k for k, v in correcciones.items() if v['correcta']]
                pista = next(v['pista'] for v in correcciones.values() if not v['correcta'])
                publica = reto.publica()
            clave = uuid4()
            db.execute('INSERT INTO retos(id,perfil,dia,letra,pista,premio) VALUES (%s,%s,%s,%s,%s,%s)',
                       (clave, perfil, ahora.date(), letra, pista, familia.reglas(db,premios)["premios"][familia.TIPOS[pedido.tipo]]*60 if familiar else premio))
            return {'reto': clave, 'ficha': publica}

    @app.post('/perfiles/{perfil}/retos/{reto}/responder')
    def responder(perfil: UUID, reto: UUID, datos: Respuesta) -> Resultado:
        with turno(perfil) as (db, ahora, _, _activa):
            r = db.execute('SELECT * FROM retos WHERE id=%s AND perfil=%s', (reto, perfil)).fetchone()
            if not r:
                raise HTTPException(404, 'Reto desconocido')
            if r['dia'] != ahora.date():
                raise HTTPException(410, 'El reto venció')
            if r['resuelto'] is not None:
                if datos.opcion != r['letra']:
                    raise HTTPException(409, 'Reto ya resuelto')
                return {'correcta': True, 'pista': None, 'credito_s': r['credito']}
            if datos.opcion != r['letra']:
                return {'correcta': False, 'pista': r['pista'], 'credito_s': 0}
            dia = db.execute('SELECT * FROM dias WHERE dia=%s', (r['dia'],)).fetchone()
            credito = min(r['premio'], dia['limite'] - dia['ganado'])
            if familiar:
                ganado,uso=cuenta(db,perfil,ahora,_activa)
                credito=max(0,min(credito,3600-ganado+uso,familia.topes(ahora,familia.reglas(db,premios)["horas"])[0]-ganado))
            db.execute('UPDATE dias SET ganado=ganado+%s WHERE dia=%s', (credito, r['dia']))
            db.execute('UPDATE retos SET resuelto=%s,credito=%s WHERE id=%s', (ahora, credito, reto))
            return {'correcta': True, 'pista': None, 'credito_s': credito}

    @app.get('/perfiles/{perfil}/saldo')
    def saldo(perfil: UUID) -> Saldo:
        with turno(perfil) as (db, ahora, _, activa):
            d = db.execute('SELECT * FROM dias WHERE dia=%s', (ahora.date(),)).fetchone()
            ganado, uso = cuenta(db, perfil, ahora, activa)
            return {'dia': d['dia'], 'limite_s': familia.topes(ahora,familia.reglas(db,premios)["horas"])[0] if familiar else d['limite'], 'ganado_s': ganado,
                    'usado_s': uso, 'disponible_s': max(0, ganado - uso), 'en_uso': bool(activa)}

    @app.post('/perfiles/{perfil}/youtube')
    def iniciar(perfil: UUID, datos: Inicio) -> Sesion:
        with turno(perfil) as (db, ahora, _, activa):
            previa = db.execute('SELECT * FROM sesiones WHERE id=%s', (datos.solicitud,)).fetchone()
            if previa:
                if previa['app'] != datos.app or previa['perfil'] != perfil or previa['fin'] is not None:
                    raise HTTPException(409, 'Solicitud ya utilizada')
                return {'sesion': previa['id'], 'vence': previa['vence'].astimezone(ZONA),
                        'restante_ms': int((previa['vence']-ahora).total_seconds()*1000)}
            if activa:
                raise HTTPException(409, 'Ya hay una sesión en curso')
            ganado, uso = cuenta(db, perfil, ahora, activa)
            resto = familia.disponible(db,perfil,ahora,datos.app,ganado,uso,familia.reglas(db,premios)["horas"]) if familiar else ganado - uso
            if resto <= 0:
                raise HTTPException(403, 'Saldo agotado')
            corte = datetime.combine(ahora.date() + timedelta(days=1), time.min, ZONA)
            vence = min(corte, ahora + timedelta(seconds=resto))
            db.execute('INSERT INTO sesiones(id,perfil,dia,inicio,vence,app) VALUES (%s,%s,%s,%s,%s,%s)',
                       (datos.solicitud, perfil, ahora.date(), ahora, vence, datos.app))
            return {'sesion': datos.solicitud, 'vence': vence, 'restante_ms': int((vence-ahora).total_seconds()*1000)}

    @app.post('/perfiles/{perfil}/youtube/{sesion}/cerrar')
    def detener(perfil: UUID, sesion: UUID) -> Cierre:
        with turno(perfil) as (db, ahora, _, _activa):
            s = db.execute('SELECT * FROM sesiones WHERE id=%s AND perfil=%s', (sesion, perfil)).fetchone()
            if not s:
                raise HTTPException(404, 'Sesión desconocida')
            fin = s['fin'] or cerrar(db, s, ahora)
            return {'sesion': sesion, 'fin': fin.astimezone(ZONA)}

    return app
