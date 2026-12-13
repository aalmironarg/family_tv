"""Pruebas de integración en una base efímera sin conexiones TCP."""
import asyncio
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from importlib.util import find_spec
from pathlib import Path
from uuid import uuid4

import httpx
import psycopg

from backend.api import ZONA, crear_app, migrar


class Cliente:
    """Un cliente ASGI por petición, sin puertos ni estado entre hilos."""
    def __init__(self, app):
        self.app = app

    async def solicitar(self, metodo, url, **kwargs):
        transporte = httpx.ASGITransport(app=self.app)
        async with httpx.AsyncClient(transport=transporte, base_url='http://test') as cliente:
            return await cliente.request(metodo, url, **kwargs)

    def get(self, url):
        return asyncio.run(self.solicitar('GET', url))

    def post(self, url, **kwargs):
        return asyncio.run(self.solicitar('POST', url, **kwargs))


class Integracion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if sys.platform != 'linux' or os.geteuid() == 0:
            raise RuntimeError('Usá Linux con usuario sin privilegios')
        tmp = tempfile.TemporaryDirectory(prefix='ftv-')
        cls.addClassCleanup(tmp.cleanup)
        raiz = Path(tmp.name)
        datos = raiz / 'pg'
        binarios = Path(find_spec('pgserver').origin).parent / 'pginstall' / 'bin'
        subprocess.run([binarios / 'initdb', '-D', datos, '-U', 'pruebas', '--auth-local=trust',
                        '--auth-host=reject', '--no-locale', '-E', 'UTF8'],
                       check=True, stdout=subprocess.DEVNULL)
        pg = [binarios / 'pg_ctl', '-D', datos, '-w', '-s']
        subprocess.run([*pg, '-l', raiz / 'postgres.log', '-o', f"-h '' -k {raiz}", 'start'], check=True)
        cls.addClassCleanup(subprocess.run, [*pg, 'stop', '-m', 'fast'], check=True)
        cls.dsn = f'host={raiz} user=pruebas dbname=postgres'
        migrar(cls.dsn)
        migrar(cls.dsn)
        with psycopg.connect(cls.dsn) as db:
            assert db.execute('SHOW listen_addresses').fetchone()[0] == ''

    def setUp(self):
        with psycopg.connect(self.dsn) as db:
            db.execute('TRUNCATE sesiones,retos,dias,perfiles')
        self.ahora = datetime(2026, 12, 13, 17, 0, tzinfo=ZONA)
        self.reiniciar()
        self.a, self.b = self.perfil(), self.perfil()

    def reiniciar(self, **config):
        self.c = Cliente(crear_app(self.dsn, reloj=lambda: self.ahora, **config))

    def perfil(self):
        r = self.c.post('/perfiles', json={'nivel': 2})
        self.assertEqual(r.status_code, 201)
        return '/perfiles/' + r.json()['perfil']

    def saldo(self, ruta=None):
        return self.c.get((ruta or self.a) + '/saldo').json()

    def reto(self, ruta=None, tipo='serie'):
        ruta = ruta or self.a
        r = self.c.post(ruta + '/retos', json={'tipo': tipo})
        self.assertEqual(r.status_code, 201)
        data = r.json()
        self.assertEqual(set(data), {'ficha', 'reto'})
        self.assertEqual(set(data['ficha']), {'opciones', 'nivel', 'consigna', 'tipo'})
        with psycopg.connect(self.dsn) as db:
            letra, = db.execute('SELECT letra FROM retos WHERE id=%s', (data['reto'],)).fetchone()
        return ruta + '/retos/' + data['reto'] + '/responder', letra

    def ganar(self, ruta=None):
        url, letra = self.reto(ruta)
        return self.c.post(url, json={'opcion': letra}).json()['credito_s']

    def iniciar(self, ruta=None, clave=None):
        return self.c.post((ruta or self.a) + '/youtube', json={'solicitud': clave or str(uuid4())})

    def test_privacidad_y_errores(self):
        for tipo in ['serie', 'reparto', 'cambios']:
            url, letra = self.reto(tipo=tipo)
            otra = next(k for k in 'ABC' if k != letra)
            self.assertEqual(self.c.post(url.replace(self.a, self.b), json={'opcion': letra}).status_code, 404)
            for invalida in [{'opcion': 'X'}, {'opcion': letra, 'premio': 3600}]:
                self.assertEqual(self.c.post(url, json=invalida).status_code, 422)
            r = self.c.post(url, json={'opcion': otra}).json()
            self.assertTrue(r['pista'])
            self.assertFalse(r['correcta'])
            self.assertEqual(r['credito_s'], 0)
            self.assertEqual(self.c.post(url, json={'opcion': letra}).json()['credito_s'], 300)
            self.assertEqual(self.c.post(url, json={'opcion': otra}).status_code, 409)
        self.assertEqual(self.saldo()['ganado_s'], 900)
        self.assertEqual(self.c.post('/perfiles', json={'nivel': True}).status_code, 422)

    def test_doble_envio_concurrente(self):
        url, letra = self.reto()
        with ThreadPoolExecutor(6) as pool:
            respuestas = list(pool.map(lambda _: self.c.post(url, json={'opcion': letra}).json(), range(12)))
        self.assertTrue(all(r == respuestas[0] for r in respuestas))
        self.assertEqual(self.saldo(self.b)['ganado_s'], 300)

    def test_tope_compartido_incluso_tras_consumir(self):
        self.assertEqual(self.iniciar().status_code, 403)
        self.reiniciar(premio=700)
        for i in range(5):
            self.assertEqual(self.ganar(self.b if i % 2 else self.a), 700)
        self.assertEqual(self.ganar(), 100)
        self.assertEqual(self.iniciar().status_code, 200)
        self.ahora += timedelta(hours=2)
        self.assertEqual(self.saldo(self.b)['usado_s'], 3600)
        self.assertEqual(self.ganar(self.b), 0)
        self.assertEqual(self.iniciar(self.b).status_code, 403)
        self.assertEqual(self.saldo()['disponible_s'], 0)

    def test_sesion_unica_reinicio_y_cierre_repetido(self):
        self.ganar()
        clave = str(uuid4())
        r = self.iniciar(clave=clave).json()
        self.assertEqual(self.iniciar(clave=clave).json(), r)
        self.ahora += timedelta(seconds=45)
        self.reiniciar()
        self.assertEqual(self.saldo(self.b)['disponible_s'], 255)
        self.assertEqual(self.iniciar(self.b).status_code, 409)
        url = self.a + '/youtube/' + clave + '/cerrar'
        self.assertEqual(self.c.post(url.replace(self.a, self.b)).status_code, 404)
        fin = self.c.post(url).json()
        self.ahora += timedelta(seconds=30)
        self.assertEqual(self.c.post(url).json(), fin)
        self.assertEqual(self.iniciar(clave=clave).status_code, 409)
        self.assertEqual(self.saldo()['usado_s'], 45)
        self.assertEqual(self.iniciar(self.b).status_code, 200)

    def test_corte_a_medianoche(self):
        self.ahora = self.ahora.replace(hour=23, minute=59, second=50)
        url, letra = self.reto()
        self.ganar()
        r = self.iniciar().json()
        self.assertEqual(datetime.fromisoformat(r['vence']), self.ahora + timedelta(seconds=10))
        self.ahora += timedelta(seconds=12)
        self.assertEqual(self.c.post(url, json={'opcion': letra}).status_code, 410)
        self.assertEqual(self.saldo()['disponible_s'], 0)
        self.assertFalse(self.saldo()['en_uso'])
        self.assertEqual(self.saldo()['usado_s'], 0)
        with psycopg.connect(self.dsn) as db:
            self.assertEqual(db.execute('SELECT usado FROM dias ORDER BY dia').fetchone()[0], 10)

    def test_dos_aperturas_simultaneas(self):
        self.ganar()
        with ThreadPoolExecutor(2) as pool:
            estados = list(pool.map(lambda p: self.iniciar(p).status_code, (self.a, self.b)))
        self.assertEqual(sorted(estados), [200, 409])

    def test_configuracion(self):
        for config in ({'premio': 0}, {'limite': 3601}, {'premio': True}, {'limite': 60}):
            with self.assertRaises(ValueError):
                crear_app(self.dsn, **config)
        self.assertEqual(len(self.c.get('/openapi.json').json()['paths']), 6)
