import secrets
import unittest
from datetime import datetime, timedelta, timezone
from backend import adultos


class Politica(unittest.TestCase):
    def test_formato(self):
        self.assertTrue(adultos.valido('012345'))
        for invalido in [None, 123456, '12', '１２３４５６', '1234567', '123456\n']:
            self.assertFalse(adultos.valido(invalido))

    def test_intentos(self):
        ahora = datetime.now(timezone.utc)
        sal = secrets.token_bytes(16)
        fila = dict(sal=None, bloqueo=None, fallos=0)
        self.assertEqual(adultos.intento(fila, '000123', ahora), 'pendiente')
        fila.update(sal=sal, firma=adultos.cifra('000123', sal))
        for _ in range(4):
            self.assertEqual(adultos.intento(fila, '123456', ahora), 'incorrecto')
        self.assertEqual(adultos.intento(fila, '123456', ahora), 'bloqueado')
        self.assertEqual(adultos.intento(fila, '000123', ahora), 'bloqueado')
        self.assertEqual(adultos.intento(fila, '000123', ahora+timedelta(seconds=60)), 'ok')

    def test_caducidad(self):
        token = secrets.token_hex(32)
        ahora = datetime.now(timezone.utc)
        fila = dict(sesion=adultos.huella(token), vence=ahora+timedelta(seconds=1))
        self.assertTrue(adultos.vigente(fila, token, ahora))
        self.assertFalse(adultos.vigente(fila, token, fila['vence']))
        self.assertFalse(adultos.vigente(fila, secrets.token_hex(32), ahora))
        fila.update(sesion=None, vence=None)
        self.assertFalse(adultos.vigente(fila, token, ahora))


class Integracion(unittest.TestCase):
    def test_panel_tv(self):
        from backend import panel, familia, api
        from backend.laboratorio import base_temporal, Cliente
        from hashlib import sha256
        with base_temporal() as dsn:
            secreto = secrets.token_hex(32)
            admin = Cliente(panel.crear(dsn, sha256(secreto.encode()).hexdigest(), familia.PREMIOS))
            cabecera = {'Authorization': 'Bearer '+secreto}
            app = api.crear_app(dsn)
            adultos.television(app, dsn)
            tv = Cliente(app)
            def guardar(**datos):
                return admin.put('/adultos', headers=cabecera, json=datos)
            def entrar(pin):
                return tv.post('/adultos/verificar', json={'pin':pin}).json()
            def activa(token):
                return tv.post('/adultos/sesion', json={'sesion':token}).json()['activa']
            self.assertEqual(admin.get('/adultos').status_code, 401)
            self.assertEqual(admin.put('/adultos',json={}).status_code, 401)
            self.assertEqual(entrar('012345')['estado'], 'pendiente')
            datos = dict(accion='pin', version=1, minutos=15, pin='012345', confirmacion='123456')
            self.assertEqual(guardar(**datos).status_code, 422)
            datos['confirmacion']=datos['pin']
            r=guardar(**datos)
            self.assertEqual(r.status_code, 200)
            self.assertNotIn(datos['pin'], r.text)
            self.assertEqual(guardar(**datos).status_code,409)
            acceso=entrar('012345')
            self.assertEqual(acceso['segundos'],900)
            self.assertTrue(activa(acceso['sesion']))
            datos.update(version=2, pin='098765', confirmacion='098765')
            self.assertEqual(guardar(**datos).status_code,200)
            self.assertFalse(activa(acceso['sesion']))
            self.assertEqual(entrar('012345')['estado'],'incorrecto')
            token=entrar('098765')['sesion']
            self.assertEqual(guardar(accion='cerrar').status_code,200)
            self.assertFalse(activa(token))
            self.assertEqual(guardar(accion='duracion',version=3,minutos=181).status_code,422)
            self.assertEqual(guardar(accion='duracion',version=3,minutos=60).status_code,200)
            self.assertEqual(entrar('098765')['segundos'],3600)
