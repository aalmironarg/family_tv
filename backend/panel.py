from datetime import datetime
from pathlib import Path
from hmac import compare_digest
from hashlib import sha256
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from backend import familia
from backend.api import ZONA


def crear(dsn, huella, premios):
    app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
    with psycopg.connect(dsn) as db:
        db.execute('INSERT INTO panel_config VALUES(1,1,%s) ON CONFLICT DO NOTHING',
                   (Jsonb(dict(premios=premios,horas=familia.HORAS)),))

    @app.middleware('http')
    async def acceso(req: Request, call_next):
        if req.url.path!='/':
            token=req.headers.get('authorization','')
            if not token.startswith('Bearer ') or not compare_digest(sha256(token[7:].encode()).hexdigest(),huella):
                return Response(status_code=401)
        res=await call_next(req)
        res.headers['Cache-Control']='no-store'
        res.headers['Content-Security-Policy']="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
        res.headers['X-Content-Type-Options']='nosniff'
        return res

    @app.get('/')
    def pagina():
        return HTMLResponse(Path(__file__).with_name('panel.html').read_text('utf8'))

    @app.get('/estado')
    def estado():
        with psycopg.connect(dsn,row_factory=dict_row) as db:
            config=db.execute('SELECT version,datos FROM panel_config WHERE id=1').fetchone()
            ahora=datetime.now(ZONA)
            config['perfiles']=db.execute('''
                WITH uso AS (SELECT perfil,app,fin IS NULL AND vence>%(ahora)s AS activo,
                greatest(0,ceil(extract(epoch FROM least(coalesce(fin,vence),%(ahora)s)-inicio))) AS s
                FROM sesiones WHERE dia=%(dia)s)
                SELECT nivel,(SELECT count(*) FROM retos WHERE perfil=p.id AND dia=%(dia)s AND resuelto IS NOT NULL) AS aciertos,
                (SELECT coalesce(sum(credito),0) FROM retos WHERE perfil=p.id AND dia=%(dia)s) AS ganado,
                coalesce(sum(s),0)::int AS usado,coalesce(sum(s) FILTER(WHERE app=%(yt)s),0)::int AS youtube,
                coalesce(bool_or(activo),false) AS activo FROM perfiles p LEFT JOIN uso ON p.id=uso.perfil
                GROUP BY p.id ORDER BY nivel,p.id''',dict(ahora=ahora,dia=ahora.date(),yt=familia.YT)).fetchall()
            config['hora']=ahora.strftime('%d/%m · %H:%M:%S')
            return config

    @app.put('/reglas')
    def guardar(cambio:dict):
        try:
            datos=familia.validar(cambio.get('datos'))
            if type(cambio.get('version'))!=int:
                raise ValueError
        except ValueError:
            raise HTTPException(422,'Revisá los valores')
        with psycopg.connect(dsn) as db:
            db.execute('SELECT pg_advisory_xact_lock(7600541)')
            fila=db.execute('UPDATE panel_config SET datos=%s,version=version+1 WHERE id=1 AND version=%s RETURNING version',
                            (Jsonb(datos),cambio['version'])).fetchone()
            if not fila:
                raise HTTPException(409,'Actualizá antes de editar')
            return dict(version=fila[0])
    from backend import adultos
    adultos.panel(app, dsn)
    return app
