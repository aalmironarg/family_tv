"""Herramientas para una demostración local sin puertos ni datos reales."""
import asyncio
from contextlib import contextmanager, ExitStack
from importlib.util import find_spec
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import httpx
import psycopg

from backend.api import migrar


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


@contextmanager
def base_temporal():
    with ExitStack() as stack:
        if sys.platform != 'linux' or os.geteuid() == 0:
            raise RuntimeError('Usá Linux con usuario sin privilegios')
        tmp = tempfile.TemporaryDirectory(prefix='ftv-')
        stack.callback(tmp.cleanup)
        raiz = Path(tmp.name)
        datos = raiz / 'pg'
        binarios = Path(find_spec('pgserver').origin).parent / 'pginstall' / 'bin'
        subprocess.run([binarios / 'initdb', '-D', datos, '-U', 'pruebas', '--auth-local=trust',
                        '--auth-host=reject', '--no-locale', '-E', 'UTF8'],
                       check=True, stdout=subprocess.DEVNULL)
        pg = [binarios / 'pg_ctl', '-D', datos, '-w', '-s']
        subprocess.run([*pg, '-l', raiz / 'postgres.log', '-o', f"-h '' -k {raiz}", 'start'], check=True)
        stack.callback(subprocess.run, [*pg, 'stop', '-m', 'fast'], check=True)
        dsn = f'host={raiz} user=pruebas dbname=postgres'
        migrar(dsn)
        with psycopg.connect(dsn) as db:
            assert db.execute('SHOW listen_addresses').fetchone()[0] == ''
        yield dsn
