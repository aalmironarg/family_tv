"""Pruebas de integración en una base efímera sin conexiones TCP."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from unittest.mock import patch
from uuid import uuid4

import psycopg

from backend.api import ZONA, crear_app, migrar
from backend.laboratorio import Cliente, base_temporal
from familytv import logica, motor


class Integracion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = cls.enterClassContext(base_temporal())
        migrar(cls.dsn)  # La migración debe poder repetirse.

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


    def test_bilingue(self):
        from backend.familia import PREMIOS
        self.reiniciar(premios=dict(PREMIOS,writing=12))
        for tipo, segundos in [('reading',600),('writing',720),('reparto',600)]:
            url,letra=self.reto(tipo=tipo)
            self.assertEqual(self.c.post(url,json={'opcion':letra}).json()['credito_s'],segundos)
        self.assertEqual(self.saldo()['disponible_s'],1920)

    def test_horario(self):
        from backend.familia import PREMIOS
        self.reiniciar(premios=PREMIOS)
        self.ahora=self.ahora.replace(hour=8)
        self.ganar()
        self.assertEqual(self.iniciar().status_code,403)
        self.ahora=self.ahora.replace(hour=21,minute=59,second=0)
        datos={'solicitud':str(uuid4()),'app':'com.netflix.ninja'}
        r=self.c.post(self.a+'/youtube',json=datos)
        self.assertEqual(r.json()['restante_ms'],60000)
        datos['app']='com.disney.disneyplus'
        self.assertEqual(self.c.post(self.a+'/youtube',json=datos).status_code,409)

    def test_youtube_familiar(self):
        from backend.familia import PREMIOS
        from datetime import timedelta
        self.reiniciar(premios=dict(PREMIOS,logica=60))
        for perfil in (self.a,self.b):
            self.assertEqual(self.ganar(perfil),3600)
        self.assertEqual(self.iniciar(self.a).json()['restante_ms'],2700000)
        self.ahora+=timedelta(minutes=45)
        self.assertEqual(self.iniciar(self.b).json()['restante_ms'],900000)
        self.ahora+=timedelta(minutes=15)
        self.assertEqual(self.iniciar(self.b).status_code,403)
        r=self.c.post(self.b+'/youtube',json={'solicitud':str(uuid4()),'app':'com.disney.disneyplus'})
        self.assertEqual(r.json()['restante_ms'],2700000)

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
        self.assertEqual(self.saldo()['ganado_s'], 300)
        self.assertEqual(self.saldo(self.b)['ganado_s'], 0)
        self.assertEqual(self.iniciar(self.b).status_code, 403)

    def test_lectura_y_reconexion(self):
        for nivel in range(1, 4):
            ruta = '/perfiles/' + str(uuid4())
            for _ in range(2):
                self.assertEqual(self.c.put(ruta, json={'nivel': nivel}).status_code, 200)
            data = self.c.post(ruta+'/retos', json={'tipo': 'lectura'}).json()
            f = data['ficha']
            self.assertTrue(f['texto'] and f['titulo'])
            self.assertFalse({'correcta', 'pista'} & f.keys())
            url = ruta+'/retos/'+data['reto']+'/responder'
            for letra in 'ABC':
                if self.c.post(url, json={'opcion': letra}).json()['correcta']:
                    break
            self.reiniciar()
            self.assertEqual(self.saldo(ruta)['disponible_s'], 300)

    def test_tope_compartido_incluso_tras_consumir(self):
        self.assertEqual(self.iniciar().status_code, 403)
        self.reiniciar(premio=700)
        for i in range(5):
            self.assertEqual(self.ganar(self.b if i % 2 else self.a), 700)
        self.assertEqual(self.ganar(), 100)
        self.assertEqual(self.iniciar().status_code, 200)
        self.ahora += timedelta(hours=2)
        self.assertEqual(self.saldo()['usado_s'], 2200)
        self.assertEqual(self.saldo(self.b)['disponible_s'], 1400)
        self.assertEqual(self.iniciar(self.b).status_code, 200)
        self.ahora += timedelta(hours=1)
        self.assertEqual(self.saldo(self.b)['usado_s'], 1400)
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
        self.assertEqual(self.iniciar(clave=clave).json()['restante_ms'], 255000)
        self.assertEqual(self.saldo()['disponible_s'], 255)
        self.assertEqual(self.saldo(self.b)['disponible_s'], 0)
        self.assertEqual(self.iniciar(self.b).status_code, 409)
        url = self.a + '/youtube/' + clave + '/cerrar'
        self.assertEqual(self.c.post(url.replace(self.a, self.b)).status_code, 404)
        fin = self.c.post(url).json()
        self.ahora += timedelta(seconds=30)
        self.assertEqual(self.c.post(url).json(), fin)
        self.assertEqual(self.iniciar(clave=clave).status_code, 409)
        self.assertEqual(self.saldo()['usado_s'], 45)
        self.assertEqual(self.iniciar().status_code, 200)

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
        self.ganar(self.b)
        with ThreadPoolExecutor(2) as pool:
            estados = list(pool.map(lambda p: self.iniciar(p).status_code, (self.a, self.b)))
        self.assertEqual(sorted(estados), [200, 409])

    def test_seis_tipos_con_pistas_y_saldo(self):
        # La misma semilla en ambos lados permite contrastar el contrato de la API.
        for tipo in ('serie', 'cambios', 'reparto', 'orden', 'calendario', 'adivinanza'):
            with self.subTest(tipo=tipo), patch('backend.api.randbits', return_value=31):
                fuente = motor if tipo in ('serie', 'cambios', 'reparto') else logica
                esperado = fuente.generar(tipo, 2, 31)
                data = self.c.post(self.a + '/retos', json={'tipo': tipo}).json()
                self.assertEqual(data['ficha'], esperado.publica())
                self.assertEqual(set(data), {'ficha', 'reto'})
                url = self.a + '/retos/' + data['reto'] + '/responder'
                for letra in sorted('ABC', key=lambda k: esperado.corregir(k)['correcta']):
                    veredicto = esperado.corregir(letra)
                    respuesta = self.c.post(url, json={'opcion': letra}).json()
                    self.assertEqual(respuesta, {**veredicto, 'credito_s': 300 if veredicto['correcta'] else 0})
        self.assertEqual(self.saldo()['disponible_s'], 1800)
        self.assertEqual(self.iniciar().status_code, 200)
        self.ahora += timedelta(minutes=30)
        self.assertEqual(self.saldo()['disponible_s'], 0)
        self.assertEqual(self.iniciar().status_code, 403)

    def test_configuracion(self):
        for config in ({'premio': 0}, {'limite': 3601}, {'premio': True}, {'limite': 60}):
            with self.assertRaises(ValueError):
                crear_app(self.dsn, **config)
        self.assertEqual(len(self.c.get('/openapi.json').json()['paths']), 7)
