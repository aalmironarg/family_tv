"""Servidor manual de laboratorio. No publicar puertos ni usar con datos reales."""
from backend.laboratorio import base_piloto
import uvicorn
from backend.api import crear_app


def main():
    with base_piloto() as dsn:
        uvicorn.run(crear_app(dsn), host='127.0.0.1', port=18761,
                access_log=False, proxy_headers=False)


if __name__ == '__main__':
    main()
