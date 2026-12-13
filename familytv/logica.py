"""Motor de lógica y acertijos de Family TV.

Misma API pública que familytv.motor: generar(tipo, nivel, semilla) devuelve
un Reto con publica() y corregir(letra). La ficha pública solo contiene tipo,
nivel, consigna y opciones; la solución y la pista quedan del lado del servidor.
Solo biblioteca estándar, sin red y con datos sintéticos.
"""

import re
import unicodedata
from dataclasses import dataclass, field
from itertools import permutations
from random import Random


_TIPOS = ('orden', 'calendario', 'adivinanza')
_LETRAS = ('A', 'B', 'C')

_PISTA_ORDEN = ('Probá de nuevo. Ubicá a cada participante en una fila '
                'y revisá que se cumplan todas las pistas.')
_PISTA_CALENDARIO = ('Probá de nuevo. Contá de a un día por vez. '
                     'Cuando termina la semana, vuelve a empezar.')


@dataclass(frozen=True, slots=True)
class Reto:
    tipo: str
    nivel: int
    consigna: str
    _valores: tuple[str, str, str] = field(repr=False)
    _solucion: str = field(repr=False)
    _pista: str = field(repr=False)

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
        return {'correcta': acierto, 'pista': None if acierto else self._pista}


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize('NFD', texto.lower())
    return ''.join(c for c in sin_tildes if unicodedata.category(c) != 'Mn')


def _menciona(texto: str, palabra: str) -> bool:
    patron = r'\b' + re.escape(_normalizar(palabra)) + r'\b'
    return re.search(patron, _normalizar(texto)) is not None


def _armar(tipo: str, nivel: int, consigna: str, solucion: str,
           distractores, pista: str, azar: Random) -> Reto:
    valores = [solucion, *distractores]
    if len(valores) != 3 or any(type(v) is not str or not v.strip() for v in valores):
        raise ValueError('Hacen falta una solución y dos distractores de texto.')
    if len({_normalizar(v) for v in valores}) != 3:
        raise ValueError('Las tres opciones deben ser distintas.')
    if (_menciona(pista, solucion)
            or re.search(r'\d|\b[ABC]\b', pista)):
        raise ValueError('La pista no puede revelar la solución ni la letra.')
    azar.shuffle(valores)
    return Reto(tipo, nivel, consigna, tuple(valores), solucion, pista)


# ---------------------------------------------------------------- orden

_NOMBRES = ('Ana', 'Beto', 'Cami', 'Dani', 'Ema', 'Fede', 'Gabi', 'Juli',
            'Lola', 'Mati', 'Nico', 'Ori', 'Pía', 'Rami', 'Tito', 'Uma', 'Vale')
_LUGARES = ('primer', 'segundo', 'tercer', 'cuarto', 'quinto')
_CLASES = ('antes', 'despues', 'justo_antes', 'lugar', 'no_ultimo')


def _lugar(posicion: int, cantidad: int) -> str:
    if posicion == cantidad - 1:
        return 'último lugar'
    return f'{_LUGARES[posicion]} lugar'


def _texto_pista(pista: tuple, cantidad: int) -> str:
    clase, x, y = pista
    if clase == 'antes':
        return f'{x} llegó antes que {y}.'
    if clase == 'despues':
        return f'{x} llegó después que {y}.'
    if clase == 'justo_antes':
        return f'{x} llegó justo antes que {y}.'
    if clase == 'lugar':
        return f'{x} llegó en {_lugar(y, cantidad)}.'
    return f'{x} no llegó en último lugar.'


def _cumple(pista: tuple, llegada: tuple) -> bool:
    clase, x, y = pista
    pos = llegada.index
    if clase == 'antes':
        return pos(x) < pos(y)
    if clase == 'despues':
        return pos(x) > pos(y)
    if clase == 'justo_antes':
        return pos(x) + 1 == pos(y)
    if clase == 'lugar':
        return pos(x) == y
    return pos(x) != len(llegada) - 1


def _respuestas(participantes: tuple, pistas, posicion: int) -> set:
    return {llegada[posicion] for llegada in permutations(participantes)
            if all(_cumple(p, llegada) for p in pistas)}


def _orden(participantes, pistas, posicion: int) -> tuple[str, str]:
    """Arma la consigna y comprueba por fuerza bruta que la respuesta sea única."""
    participantes = tuple(participantes)
    cantidad = len(participantes)
    if not 3 <= cantidad <= 5 or len(set(participantes)) != cantidad:
        raise ValueError('Hacen falta de 3 a 5 participantes con nombres distintos.')
    if type(posicion) is not int or not 0 <= posicion < cantidad:
        raise ValueError('La posición pedida no existe.')
    for clase, x, y in pistas:
        if clase not in _CLASES or x not in participantes:
            raise ValueError('Pista desconocida.')
        if clase in ('antes', 'despues', 'justo_antes') and (y not in participantes or x == y):
            raise ValueError('Una relación debe unir a dos participantes distintos.')
        if clase == 'lugar' and (type(y) is not int or not 0 <= y < cantidad or y == posicion):
            raise ValueError('Una pista de lugar no puede revelar la respuesta.')
    respuestas = _respuestas(participantes, pistas, posicion)
    if not respuestas:
        raise ValueError('Las pistas se contradicen.')
    if len(respuestas) > 1:
        raise ValueError('Las pistas dejan un empate: hay más de una respuesta.')
    lista = ', '.join(participantes[:-1]) + ' y ' + participantes[-1]
    frases = ' '.join(_texto_pista(p, cantidad) for p in pistas)
    consigna = (f'Corren una carrera {lista}. {frases} '
                f'¿Quién llegó en {_lugar(posicion, cantidad)}?')
    return consigna, respuestas.pop()


def _generar_orden(nivel: int, azar: Random) -> tuple[str, str, list]:
    cantidad = nivel + 2
    llegada = tuple(azar.sample(_NOMBRES, cantidad))
    posiciones = (0, cantidad - 1) if nivel == 1 else tuple(range(cantidad))
    posicion = azar.choice(posiciones)

    candidatas = []
    for i in range(cantidad):
        for j in range(i + 1, cantidad):
            if azar.random() < 0.5:
                candidatas.append(('antes', llegada[i], llegada[j]))
            else:
                candidatas.append(('despues', llegada[j], llegada[i]))
    if nivel >= 2:
        candidatas += [('lugar', llegada[k], k) for k in (0, cantidad - 1) if k != posicion]
    if nivel == 3:
        candidatas += [('justo_antes', llegada[i], llegada[i + 1]) for i in range(cantidad - 1)]
        candidatas += [('no_ultimo', llegada[i], None) for i in range(cantidad - 1)]
    azar.shuffle(candidatas)

    participantes = tuple(sorted(llegada))
    elegidas = []
    for pista in candidatas:
        elegidas.append(pista)
        if len(_respuestas(participantes, elegidas, posicion)) == 1:
            break
    for pista in list(elegidas):
        resto = [p for p in elegidas if p != pista]
        if len(_respuestas(participantes, resto, posicion)) == 1:
            elegidas = resto
    azar.shuffle(elegidas)

    consigna, solucion = _orden(participantes, elegidas, posicion)
    distractores = azar.sample([n for n in participantes if n != solucion], 2)
    return consigna, solucion, distractores


# ----------------------------------------------------------- calendario

_DIAS = ('lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo')
_EXPRESIONES = {'anteayer': -2, 'ayer': -1, 'hoy': 0, 'mañana': 1, 'pasado mañana': 2}


def _verbo(expresion: str) -> str:
    return 'fue' if _EXPRESIONES[expresion] < 0 else 'es'


def _calendario(dia: str, referencia: str, pregunta: str) -> tuple[str, str]:
    if dia not in _DIAS:
        raise ValueError('Día desconocido.')
    if referencia not in _EXPRESIONES or pregunta not in _EXPRESIONES or referencia == pregunta:
        raise ValueError('Expresiones de tiempo inválidas.')
    hoy = _DIAS.index(dia) - _EXPRESIONES[referencia]
    solucion = _DIAS[(hoy + _EXPRESIONES[pregunta]) % 7]
    consigna = (f'Si {referencia} {_verbo(referencia)} {dia}, '
                f'¿qué día {_verbo(pregunta)} {pregunta}?')
    return consigna, solucion


def _generar_calendario(nivel: int, azar: Random) -> tuple[str, str, list]:
    if nivel == 1:
        referencia, pregunta = 'hoy', azar.choice(('mañana', 'ayer'))
    elif nivel == 2:
        referencia, pregunta = 'hoy', azar.choice(('pasado mañana', 'anteayer'))
    else:
        referencia = azar.choice(('anteayer', 'ayer', 'mañana', 'pasado mañana'))
        pregunta = azar.choice([e for e in _EXPRESIONES if e != referencia])
    dia = azar.choice(_DIAS)
    consigna, solucion = _calendario(dia, referencia, pregunta)
    indice = _DIAS.index(solucion)
    candidatos = {_DIAS[(indice + d) % 7] for d in (-2, -1, 1, 2)} | {dia}
    candidatos.discard(solucion)
    distractores = azar.sample(sorted(candidatos), 2)
    return consigna, solucion, distractores


# ----------------------------------------------------------- adivinanzas

@dataclass(frozen=True, slots=True)
class _Adivinanza:
    nivel: int
    solucion: str
    pistas: tuple[str, str]
    ayuda: str
    distractores: tuple[str, ...]


# Textos originales escritos para Family TV. Requieren revisión pedagógica.
_ADIVINANZAS = (
    _Adivinanza(1, 'paraguas',
                ('Me abren cuando llueve.', 'Te cubro la cabeza y después me cierran mojado.'),
                'Pensá en algo que se lleva en la mano los días grises.',
                ('cuchara', 'almohada', 'pelota', 'zapatilla')),
    _Adivinanza(1, 'cepillo de dientes',
                ('Tengo pelitos parejos y un mango largo.', 'Visito tu boca a la mañana y a la noche.'),
                'Pensá en algo que usás en el baño con pasta.',
                ('escoba', 'lápiz', 'tenedor', 'pincel')),
    _Adivinanza(1, 'heladera',
                ('Soy grande y vivo en la cocina.', 'Adentro de mí siempre hace frío.'),
                'Pensá en el lugar donde se guarda la leche.',
                ('horno', 'mesa', 'ventilador', 'lavarropas')),
    _Adivinanza(1, 'gato',
                ('Tengo bigotes y ronroneo cuando estoy contento.', 'Me gusta dormir al sol y jugar con ovillos.'),
                'Pensá en una mascota que dice miau.',
                ('perro', 'pez', 'loro', 'caballo')),
    _Adivinanza(1, 'luna',
                ('Salgo de noche y cambio de forma.', 'A veces estoy redonda y a veces parezco una uña.'),
                'Mirá el cielo cuando ya está oscuro.',
                ('sol', 'nube', 'lámpara', 'pelota')),
    _Adivinanza(2, 'sombra',
                ('Te sigo a todas partes, pero no tengo voz.', 'Si apagás todas las luces, desaparezco.'),
                'Pensá en algo que se dibuja en el piso cuando hay sol.',
                ('perro', 'mochila', 'espejo', 'gorra')),
    _Adivinanza(2, 'reloj',
                ('Tengo agujas pero no sé coser.', 'Doy vueltas y vueltas para marcar la hora.'),
                'Pensá en algo que mirás para saber si llegás tarde.',
                ('brújula', 'termómetro', 'regla', 'calendario')),
    _Adivinanza(2, 'libro',
                ('Tengo hojas pero no soy un árbol.', 'Si me abrís, te cuento una historia.'),
                'Pensá en algo que se pide prestado en la biblioteca.',
                ('lechuga', 'mapa', 'servilleta', 'almohada')),
    _Adivinanza(2, 'eco',
                ('Repito lo que decís, pero no tengo boca.', 'Vivo en las montañas y en los pasillos vacíos.'),
                'Probá gritar tu nombre en un lugar grande y vacío.',
                ('viento', 'radio', 'campana', 'sombra')),
    _Adivinanza(2, 'huevo',
                ('Tengo cáscara y por dentro guardo una yema.', 'Con harina y azúcar te ayudo a hacer una torta.'),
                'Pensá en algo que ponen las gallinas.',
                ('limón', 'nuez', 'banana', 'papa')),
    _Adivinanza(3, 'secreto',
                ('Me guardás sin caja y sin llave.', 'Si me contás a todos, me perdés.'),
                'Pensá en algo que se dice al oído y no se repite.',
                ('regalo', 'tesoro', 'cuento', 'chiste')),
    _Adivinanza(3, 'silencio',
                ('Si decís mi nombre, me rompés.', 'Vivo en la biblioteca y en la noche tranquila.'),
                'Pensá en lo que pasa cuando nadie hace ruido.',
                ('vidrio', 'globo', 'libro', 'almohada')),
    _Adivinanza(3, 'pozo',
                ('Cuanto más sacás de mí, más grande me hago.', 'Me hacen con una pala en la tierra.'),
                'Pensá en algo que se cava en el jardín.',
                ('montaña', 'árbol', 'balde', 'piedra')),
    _Adivinanza(3, 'camino',
                ('Me pisan todos los días y nunca me quejo.', 'Voy de un lugar a otro sin moverme.'),
                'Pensá en algo que une dos pueblos y tiene curvas.',
                ('zapato', 'alfombra', 'tren', 'pelota')),
    _Adivinanza(3, 'edad',
                ('Subo y subo y nunca bajo.', 'En cada cumpleaños me sumás una vela.'),
                'Pensá en el número de años que cumplís.',
                ('globo', 'ascensor', 'barrilete', 'humo')),
)


def _consigna_adivinanza(adivinanza: _Adivinanza) -> str:
    return f'Adivinanza. {adivinanza.pistas[0]} {adivinanza.pistas[1]} ¿Qué soy?'


def _armar_adivinanza(adivinanza: _Adivinanza, azar: Random) -> Reto:
    consigna = _consigna_adivinanza(adivinanza)
    if _menciona(consigna, adivinanza.solucion):
        raise ValueError('La adivinanza no puede nombrar su solución.')
    distractores = azar.sample(adivinanza.distractores, 2)
    return _armar('adivinanza', adivinanza.nivel, consigna, adivinanza.solucion,
                  distractores, f'Probá de nuevo. {adivinanza.ayuda}', azar)


# ------------------------------------------------------------ API pública

def generar(tipo: str, nivel: int, semilla: int) -> Reto:
    if type(tipo) is not str or tipo not in _TIPOS:
        raise ValueError('El tipo debe ser orden, calendario o adivinanza.')
    if type(nivel) is not int or nivel not in (1, 2, 3):
        raise ValueError('El nivel debe ser un entero entre 1 y 3.')
    if type(semilla) is not int:
        raise ValueError('La semilla debe ser un entero.')

    azar = Random(semilla)
    if tipo == 'adivinanza':
        opciones = [a for a in _ADIVINANZAS if a.nivel == nivel]
        return _armar_adivinanza(azar.choice(opciones), azar)
    if tipo == 'orden':
        consigna, solucion, distractores = _generar_orden(nivel, azar)
        pista = _PISTA_ORDEN
    else:
        consigna, solucion, distractores = _generar_calendario(nivel, azar)
        pista = _PISTA_CALENDARIO
    return _armar(tipo, nivel, consigna, solucion, distractores, pista, azar)
