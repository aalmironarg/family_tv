"""Empaqueta ejercicios revisables para practicar. El piloto no concede saldo real."""
from pathlib import Path
import json
from familytv import logica, motor


def banco():
    for nivel in (1, 2, 3):
        for tipo in ('cambios','serie','reparto','orden','calendario','adivinanza'):
            vistos = set()
            fuente = motor if tipo in ('cambios','serie','reparto') else logica
            for semilla in range(100):
                reto = fuente.generar(tipo, nivel, semilla)
                ficha = reto.publica()
                if ficha['consigna'] in vistos:
                    continue
                vistos.add(ficha['consigna'])
                letra, = [k for k in 'ABC' if reto.corregir(k)['correcta']]
                pista = next(reto.corregir(k)['pista'] for k in 'ABC' if k != letra)
                yield dict(nivel=nivel, tipo=tipo, pregunta=ficha['consigna'],
                           opciones=list(ficha['opciones'].values()), correcta='ABC'.index(letra), pista=pista)
                if len(vistos) == 12:
                    break
    for lectura in json.loads(Path('ejemplos/lecturas.json').read_text()):
        yield dict(tipo='lectura', **lectura)


if __name__ == '__main__':
    fichas = list(banco())
    for f in fichas:
        assert len(set(f['opciones'])) == len(f['opciones']) == 3 and f['correcta'] in range(3)
    assert all(any(f['nivel']==n and f['tipo']==t for f in fichas) for n in (1,2,3) for t in ('serie','reparto','cambios','orden','adivinanza','calendario','lectura'))
    # Solo práctica sin valor de autorización. Nunca reutilizar esta clave en el servidor.
    publicas = [{k:v for k,v in f.items() if k not in ('correcta','pista')} for f in fichas]
    privado = [[f['correcta'], f['pista']] for f in fichas]
    destino = Path('build/assets')
    destino.mkdir(exist_ok=True,parents=True)
    for nombre, datos in [('practica', publicas), ('correccion', privado)]:
        (destino / (nombre+'.json')).write_text(json.dumps(datos,ensure_ascii=False))
    print(len(fichas),'ejercicios. Máximo de caracteres',max(len(f['pregunta']) for f in fichas))
