from dataclasses import dataclass, field
from random import Random


_TIPOS = ('cambios', 'serie', 'reparto')
_LETRAS = ('A', 'B', 'C')
_PISTAS = {
    'cambios': 'Probá de nuevo. Primero restá lo que salió y después sumá lo que llegó.',
    'serie': 'Fijate cuánto aumenta la serie entre dos números vecinos.',
    'reparto': 'Primero calculá cuánto recibe cada persona y después aplicá el cambio.',
}


@dataclass(frozen=True, slots=True)
class Reto:
    tipo: str
    nivel: int
    consigna: str
    _valores: tuple[int, int, int] = field(repr=False)
    _solucion: int = field(repr=False)

    def publica(self) -> dict:
        return {
            'tipo': self.tipo,
            'nivel': self.nivel,
            'consigna': self.consigna,
            'opciones': dict(zip(_LETRAS, self._valores)),
        }

    def corregir(self, opcion: str) -> dict:
        if type(opcion) is not str or opcion not in _LETRAS:
            raise ValueError('Elegí exactamente A, B o C.')
        acierto = self._valores[_LETRAS.index(opcion)] == self._solucion
        return {'correcta': acierto, 'pista': None if acierto else _PISTAS[self.tipo]}


def _fichas(cantidad: int) -> str:
    return f'{cantidad} ficha' if cantidad == 1 else f'{cantidad} fichas'


def _cambios(inicial: int, salen: int, llegan: int) -> tuple[str, int]:
    texto = (
        f'En una caja hay {_fichas(inicial)}. '
        f'Sacás {_fichas(salen)} y después agregás {_fichas(llegan)}. '
        '¿Cuántas fichas quedan en la caja?'
    )
    return texto, inicial - salen + llegan


def _serie(inicio: int, paso: int) -> tuple[str, int]:
    numeros = [inicio + i * paso for i in range(4)]
    texto = ', '.join(map(str, numeros))
    return f'La serie aumenta siempre lo mismo. {texto}, … ¿Qué número sigue?', numeros[-1] + paso


def _reparto(total: int, personas: int, cambio: int) -> tuple[str, int]:
    verbo = 'recibe' if cambio > 0 else 'entrega'
    texto = (
        f'Se reparten {_fichas(total)} en partes iguales entre {personas} personas. '
        f'Después cada persona {verbo} {_fichas(abs(cambio))}. '
        '¿Cuántas fichas tiene ahora cada persona?'
    )
    return texto, total // personas + cambio


def _armar(tipo: str, nivel: int, datos: tuple[str, int], azar: Random) -> Reto:
    consigna, solucion = datos
    candidatos = [solucion + d for d in (-3, -2, -1, 1, 2, 3) if solucion + d >= 0]
    valores = [solucion, *azar.sample(candidatos, 2)]
    azar.shuffle(valores)
    return Reto(tipo, nivel, consigna, tuple(valores), solucion)


def generar(tipo: str, nivel: int, semilla: int) -> Reto:
    if type(tipo) is not str or tipo not in _TIPOS:
        raise ValueError('El tipo debe ser cambios, serie o reparto.')
    if type(nivel) is not int or nivel not in (1, 2, 3):
        raise ValueError('El nivel debe ser un entero entre 1 y 3.')
    if type(semilla) is not int:
        raise ValueError('La semilla debe ser un entero.')

    azar = Random(semilla)
    limite = (10, 30, 100)[nivel - 1]
    paso_maximo = (3, 7, 15)[nivel - 1]
    if tipo == 'cambios':
        inicial = azar.randint(2, limite)
        salen = azar.randint(1, inicial)
        llegan = azar.randint(1, limite - inicial + salen)
        datos = _cambios(inicial, salen, llegan)
    elif tipo == 'serie':
        inicio = azar.randint(0, limite)
        paso = azar.randint(1, paso_maximo)
        datos = _serie(inicio, paso)
    else:
        personas = azar.randint(2, (4, 6, 10)[nivel - 1])
        cuota = azar.randint(1, limite // personas)
        magnitud = azar.randint(1, min(cuota, paso_maximo))
        cambio = azar.choice((-magnitud, magnitud))
        datos = _reparto(cuota * personas, personas, cambio)
    return _armar(tipo, nivel, datos, azar)
