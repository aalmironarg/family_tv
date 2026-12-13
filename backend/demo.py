"""Juego de consola sobre la API real y una base descartable."""
from datetime import datetime, timedelta
from uuid import uuid4

from backend.api import ZONA, crear_app
from backend.laboratorio import Cliente, base_temporal


TIPOS = ('cambios', 'serie', 'reparto', 'orden', 'calendario', 'adivinanza')


def elegir(pregunta, opciones):
    while True:
        valor = input(pregunta).strip().upper()
        if valor in opciones:
            return valor
        print('Elegí una de las opciones visibles.')


def jugar(dsn):
    ahora = datetime(2026, 1, 1, 16, 0, tzinfo=ZONA)
    api = Cliente(crear_app(dsn, reloj=lambda: ahora))
    print('Family TV  |  Demo sin conexión al televisor')
    print('Cada acierto suma 5 minutos hasta un máximo de 60. El saldo se borra al salir.')
    nivel = int(elegir('Nivel (1, 2 o 3) > ', ('1', '2', '3')))
    ruta = '/perfiles/' + api.post('/perfiles', json={'nivel': nivel}).json()['perfil']
    while True:
        saldo = api.get(ruta + '/saldo').json()
        minutos = saldo['disponible_s'] // 60
        print(f'\nDisponibles: {minutos} min   |   Usados: {saldo["usado_s"] // 60} min')
        print('1 Cambios   2 Series   3 Repartos   4 Orden   5 Calendario   6 Adivinanzas')
        opcion = elegir('Elegí un reto, 7 para simular YouTube o 0 para salir > ', tuple('01234567'))
        if opcion == '0':
            return
        if opcion == '7':
            respuesta = api.post(ruta + '/youtube', json={'solicitud': str(uuid4())})
            if respuesta.status_code != 200:
                print(respuesta.json()['detail'])
                continue
            sesion = respuesta.json()['sesion']
            ahora += timedelta(minutes=min(5, minutos))
            api.post(ruta + '/youtube/' + sesion + '/cerrar').raise_for_status()
            print('Simulación de 5 minutos de YouTube completada.')
            continue
        tipo = TIPOS[int(opcion) - 1]
        reto = api.post(ruta + '/retos', json={'tipo': tipo}).json()
        print('\n' + reto['ficha']['consigna'])
        for letra, texto in reto['ficha']['opciones'].items():
            print(f'  {letra}  {texto}')
        while True:
            letra = elegir('A, B o C (0 para volver) > ', tuple('ABC0'))
            if letra == '0':
                break
            r = api.post(ruta + '/retos/' + reto['reto'] + '/responder', json={'opcion': letra}).json()
            if r['correcta']:
                print('¡Muy bien! +5 minutos.' if r['credito_s'] else '¡Muy bien! Ya llegaste al límite diario.')
                break
            print(r['pista'])


if __name__ == '__main__':
    try:
        with base_temporal() as temporal:
            jugar(temporal)
    except (EOFError, KeyboardInterrupt):
        print('\nFin de la demo.')
