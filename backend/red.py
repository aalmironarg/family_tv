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
    import threading
    from backend.panel import crear
    carpeta = Path('resultados/red')
    with base_piloto() as dsn:
        archivo = carpeta/'premios.json'
        premios=familia.cargar(archivo if archivo.exists() else None)
        app=proteger(crear_app(dsn,premios=premios),carpeta/'tv.sha256')
        from backend import adultos
        adultos.television(app, dsn)
        opciones=dict(host='0.0.0.0',proxy_headers=False,access_log=False,
                      ssl_keyfile=str(carpeta/'servidor.key'),ssl_certfile=str(carpeta/'servidor.crt'))
        admin=carpeta/'admin.sha256'
        if not admin.exists():
            return uvicorn.run(app,port=18762,**opciones)
        huella=admin.read_text().strip()
        if not re.fullmatch('[0-9a-f]{64}',huella):
            raise ValueError('Huella inválida')
        panel=uvicorn.Server(uvicorn.Config(crear(dsn,huella,premios),port=18763,**opciones))
        hilo=threading.Thread(target=panel.run,daemon=True)
        hilo.start()
        try:
            uvicorn.run(app,port=18762,**opciones)
        finally:
            panel.should_exit=True
            hilo.join(5)

if __name__ == '__main__':
    main()
