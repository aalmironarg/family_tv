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

    def put(self, url, **kwargs):
        return asyncio.run(self.solicitar('PUT', url, **kwargs))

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
        yield from _postgres(raiz, stack)


@contextmanager
def base_piloto():
    if sys.platform != 'linux' or os.geteuid() == 0:
        raise RuntimeError('Usá Linux con usuario sin privilegios')
    raiz = Path(__file__).resolve().parents[1] / 'resultados' / 'pg-piloto'
    raiz.mkdir(mode=0o700, parents=True, exist_ok=True)
    if raiz.is_symlink() or raiz.stat().st_mode & 0o077 or raiz.stat().st_uid != os.geteuid():
        raise RuntimeError('El directorio de laboratorio debe ser privado')
    with ExitStack() as stack:
        yield from _postgres(raiz, stack)


def _postgres(raiz, stack):
    datos = raiz / 'pg'
    binarios = Path(find_spec('pgserver').origin).parent / 'pginstall' / 'bin'
    if not (datos / 'PG_VERSION').exists():
        subprocess.run([binarios / 'initdb', '-D', datos, '-U', 'pruebas', '--auth-local=trust',
                        '--auth-host=reject', '--no-locale', '-E', 'UTF8'],
                       check=True, stdout=subprocess.DEVNULL)
    pg = [binarios / 'pg_ctl', '-D', datos, '-w', '-s']
    subprocess.run([*pg, '-l', raiz / 'postgres.log', '-o', f"-h '' -k {raiz}", 'start'], check=True)
    stack.callback(subprocess.run, [*pg, 'stop', '-m', 'fast'], check=True)
    dsn = f'host={raiz} user=pruebas dbname=postgres'
    if raiz.name=='pg-piloto' and not (raiz/'pre-panel.dump').exists():
        with psycopg.connect(dsn) as db:
            anterior=db.execute("SELECT to_regclass('public.perfiles') IS NOT NULL").fetchone()[0]
        if anterior:
            temporal=raiz/'pre-panel.tmp'
            subprocess.run([binarios/'pg_dump','-Fc','-f',temporal,dsn],check=True)
            subprocess.run([binarios/'pg_restore','-l',temporal],stdout=subprocess.DEVNULL,check=True)
            temporal.rename(raiz/'pre-panel.dump')
    migrar(dsn)
    with psycopg.connect(dsn) as db:
        assert db.execute('SHOW listen_addresses').fetchone()[0] == ''
    yield dsn
