"""API de un hogar. Solo HTTPS y una huella de dispositivo aprobada."""
from hashlib import sha256
from pathlib import Path
from secrets import compare_digest
import re
import uvicorn
from fastapi import Request
from fastapi.responses import JSONResponse
from backend.api import crear_app, migrar
from backend import familia
from backend.laboratorio import base_piloto


def proteger(app, archivo):
    @app.middleware('http')
    async def autenticar(request: Request, call_next):
        linea = request.headers.get('authorization', '')
        coincidencia = re.fullmatch('Bearer ([0-9a-f]{64})', linea)
        autorizada = archivo.read_text().strip() if archivo.is_file() else ''
        if not coincidencia or not re.fullmatch('[0-9a-f]{64}', autorizada) or not compare_digest(
                sha256(coincidencia[1].encode()).hexdigest(), autorizada):
            return JSONResponse({'detail': 'Dispositivo no vinculado'}, status_code=401)
        return await call_next(request)
    return app


def main():
    carpeta = Path('resultados/red')
    with base_piloto() as dsn:
        migrar(dsn)
        archivo = carpeta/'premios.json'
        app = proteger(crear_app(dsn, premios=familia.cargar(archivo if archivo.exists() else None)), carpeta/'tv.sha256')
        uvicorn.run(app, host='0.0.0.0', port=18762, proxy_headers=False, access_log=False,
                    ssl_keyfile=str(carpeta/'servidor.key'), ssl_certfile=str(carpeta/'servidor.crt'))


if __name__ == '__main__':
    main()
