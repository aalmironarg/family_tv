"""Un hogar, una TV vinculada. Solo el panel administra el secreto."""
from datetime import timedelta
import hashlib
import hmac
import re
import secrets
from contextlib import contextmanager


def cifra(pin, sal):
    return hashlib.pbkdf2_hmac('sha256', pin.encode('ascii'), sal, 600000)


def valido(pin):
    return isinstance(pin, str) and bool(re.fullmatch('[0-9]{6}', pin))


def intento(fila, pin, ahora):
    if fila['bloqueo'] and ahora < fila['bloqueo']:
        return 'bloqueado'
    if not fila['sal']:
        return 'pendiente'
    if valido(pin) and hmac.compare_digest(cifra(pin, fila['sal']), fila['firma']):
        return 'ok'
    fila['fallos'] += 1
    if fila['fallos'] >= 5:
        fila.update(fallos=0, bloqueo=ahora + timedelta(minutes=1))
        return 'bloqueado'
    return 'incorrecto'


def huella(token):
    return hashlib.sha256(token.encode()).digest()


def vigente(fila, token, ahora):
    return bool(fila['vence'] and fila['vence'] > ahora and isinstance(token, str)
                and len(token) == 64 and hmac.compare_digest(fila['sesion'], huella(token)))


@contextmanager
def transaccion(dsn):
    import psycopg
    from psycopg.rows import dict_row
    with psycopg.connect(dsn, row_factory=dict_row) as db:
        fila = db.execute('SELECT * FROM control_adulto WHERE id=1 FOR UPDATE').fetchone()
        ahora = db.execute('SELECT clock_timestamp() AS hora').fetchone()['hora']
        yield db, fila, ahora


def estado(fila, ahora):
    def segundos(campo):
        fin = fila[campo]
        return max(0, int((fin-ahora).total_seconds())) if fin else 0
    return dict(configurado=bool(fila['sal']), minutos=fila['minutos'],
                restante=segundos('vence'), bloqueo=segundos('bloqueo'), version=fila['version'])


def panel(app, dsn):
    from fastapi import HTTPException

    @app.get('/adultos')
    def consultar():
        with transaccion(dsn) as (_, fila, ahora):
            return estado(fila, ahora)

    @app.put('/adultos')
    def cambiar(cambio: dict):
        with transaccion(dsn) as (db, fila, ahora):
            accion = cambio.get('accion')
            if accion == 'cerrar':
                db.execute('UPDATE control_adulto SET sesion=NULL, vence=NULL WHERE id=1')
            else:
                if type(cambio.get('version')) is not int or cambio['version'] != fila['version']:
                    raise HTTPException(409, 'Recargá la configuración')
                minutos = cambio.get('minutos')
                if type(minutos) is not int or not 1 <= minutos <= 180:
                    raise HTTPException(422, 'Duración inválida')
                if accion == 'pin':
                    pin = cambio.get('pin')
                    if not valido(pin) or pin != cambio.get('confirmacion'):
                        raise HTTPException(422, 'Revisá el PIN')
                    sal = secrets.token_bytes(16)
                    db.execute('UPDATE control_adulto SET sal=%s,firma=%s,fallos=0,bloqueo=NULL WHERE id=1',
                               (sal, cifra(pin, sal)))
                elif accion != 'duracion' or not fila['sal']:
                    raise HTTPException(422, 'Configurá el PIN')
                db.execute('''UPDATE control_adulto SET minutos=%s, version=version+1,
                              sesion=NULL, vence=NULL WHERE id=1''', (minutos,))
            return estado(db.execute('SELECT * FROM control_adulto WHERE id=1').fetchone(), ahora)


def television(app, dsn):
    @app.post('/adultos/verificar')
    def verificar(datos: dict):
        with transaccion(dsn) as (db, fila, ahora):
            resultado = intento(fila, datos.get('pin'), ahora)
            if resultado != 'ok':
                db.execute('UPDATE control_adulto SET fallos=%s,bloqueo=%s WHERE id=1',
                           (fila['fallos'], fila['bloqueo']))
                return dict(estado=resultado)
            token = secrets.token_hex(32)
            segundos = fila['minutos']*60
            db.execute('''UPDATE control_adulto SET sesion=%s,vence=%s,fallos=0,bloqueo=NULL
                          WHERE id=1''', (huella(token), ahora+timedelta(seconds=segundos)))
            return dict(estado='ok', sesion=token, segundos=segundos)

    @app.post('/adultos/sesion')
    def sesion(datos: dict):
        with transaccion(dsn) as (db, fila, ahora):
            if not vigente(fila, datos.get('sesion'), ahora):
                return dict(activa=False)
            if datos.get('cerrar') is True:
                db.execute('UPDATE control_adulto SET sesion=NULL,vence=NULL WHERE id=1')
                return dict(activa=False)
            return dict(activa=True)
