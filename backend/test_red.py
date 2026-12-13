import asyncio
import hashlib
import secrets
import tempfile
from pathlib import Path
from unittest import TestCase
from backend.api import crear_app
from backend.laboratorio import Cliente
from backend.red import proteger


class Red(TestCase):
    def test_autorizacion(self):
        with tempfile.TemporaryDirectory() as d:
            archivo = Path(d)/'tv.sha256'
            cliente = Cliente(proteger(crear_app(''), archivo))
            token = secrets.token_hex(32)
            def estado(valor):
                return asyncio.run(cliente.solicitar('GET', '/openapi.json', headers={
                    'Authorization': 'Bearer '+valor})).status_code
            self.assertEqual(estado(token), 401)
            archivo.write_text(hashlib.sha256(token.encode()).hexdigest())
            self.assertEqual(estado(token), 200)
            self.assertEqual(estado(archivo.read_text()), 401)
            self.assertEqual(cliente.get('/openapi.json').status_code, 401)
            archivo.unlink()
            self.assertEqual(estado(token), 401)
