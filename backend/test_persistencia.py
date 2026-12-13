"""Reinicio real de PostgreSQL en un directorio privado descartable."""
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from uuid import uuid4

from backend.api import crear_app, ZONA
from backend.laboratorio import Cliente, base_piloto
from backend import piloto


class Persistencia(TestCase):
    def test_reinicio_postgres(self):
        with ExitStack() as stack:
            raiz = Path(stack.enter_context(TemporaryDirectory()))
            stack.enter_context(patch('backend.laboratorio.__file__', str(raiz/'backend'/'laboratorio.py')))
            ruta = '/perfiles/' + str(uuid4())
            def cliente(dsn):
                return Cliente(crear_app(dsn, reloj=lambda: datetime(2026, 1, 8, 15, tzinfo=ZONA)))
            with base_piloto() as dsn:
                c = cliente(dsn)
                self.assertEqual(c.put(ruta, json={'nivel': 1}).status_code, 200)
                reto = c.post(ruta+'/retos', json={'tipo': 'lectura'}).json()
                url = ruta+'/retos/'+reto['reto']+'/responder'
                for letra in 'ABC':
                    if c.post(url, json={'opcion': letra}).json()['correcta']:
                        break
                self.assertEqual(c.get(ruta+'/saldo').json()['disponible_s'], 300)
            with base_piloto() as dsn:
                c = cliente(dsn)
                self.assertEqual(c.put(ruta, json={'nivel': 1}).status_code, 200)
                self.assertEqual(c.put(ruta, json={'nivel': 2}).status_code, 409)
                self.assertEqual(c.post(url, json={'opcion': letra}).json()['credito_s'], 300)
                self.assertEqual(c.get(ruta+'/saldo').json()['disponible_s'], 300)
            with patch('backend.piloto.uvicorn.run') as run:
                piloto.main()
                self.assertEqual(run.call_args.kwargs['host'], '127.0.0.1')
                self.assertEqual(run.call_args.kwargs['port'], 18761)
