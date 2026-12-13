import json
import re
import unicodedata
import unittest
from itertools import permutations
from pathlib import Path
from random import Random

from familytv import logica


# Tablas propias de la prueba: no se importan del generador.
DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']
DESPLAZAMIENTO = {'anteayer': -2, 'ayer': -1, 'hoy': 0, 'mañana': 1, 'pasado mañana': 2}
ORDINAL = {'primer': 0, 'segundo': 1, 'tercer': 2, 'cuarto': 3, 'quinto': 4}

# Clave independiente: un fragmento distintivo de cada adivinanza y su solución.
CLAVE = {
    'Me abren cuando llueve': 'paraguas',
    'pelitos parejos': 'cepillo de dientes',
    'vivo en la cocina': 'heladera',
    'ronroneo': 'gato',
    'parezco una uña': 'luna',
    'no tengo voz': 'sombra',
    'no sé coser': 'reloj',
    'no soy un árbol': 'libro',
    'Repito lo que decís': 'eco',
    'guardo una yema': 'huevo',
    'sin caja y sin llave': 'secreto',
    'Si decís mi nombre': 'silencio',
    'Cuanto más sacás de mí': 'pozo',
    'sin moverme': 'camino',
    'nunca bajo': 'edad',
}

PRIVADO = r'solución|respuesta|semilla|correcta|clave|referencia|_valores|_pista'


def normalizar(texto):
    texto = unicodedata.normalize('NFD', texto.lower())
    return ''.join(c for c in texto if unicodedata.category(c) != 'Mn')


def menciona(texto, palabra):
    return re.search(r'\b' + re.escape(normalizar(palabra)) + r'\b', normalizar(texto)) is not None


class PruebasLogica(unittest.TestCase):
    # ------------------------------------------------ resolutores propios
    def resolver_orden(self, consigna):
        m = re.fullmatch(r'Corren una carrera ([^.]+)\. (.+) ¿Quién llegó en (\w+) lugar\?', consigna)
        self.assertIsNotNone(m, consigna)
        lista, cuerpo, lugar = m.groups()
        previos, ultimo = lista.rsplit(' y ', 1)
        nombres = previos.split(', ') + [ultimo]
        self.assertEqual(len(nombres), len(set(nombres)))
        self.assertTrue(3 <= len(nombres) <= 5)
        n = len(nombres)
        posicion = n - 1 if lugar == 'último' else ORDINAL[lugar]
        self.assertLess(posicion, n)

        condiciones = []
        for frase in re.findall(r'[^.]+\.', cuerpo):
            frase = frase.strip()
            if m := re.fullmatch(r'(\w+) llegó antes que (\w+)\.', frase):
                x, y = m.groups()
                condiciones.append(lambda o, x=x, y=y: o.index(x) < o.index(y))
            elif m := re.fullmatch(r'(\w+) llegó después que (\w+)\.', frase):
                x, y = m.groups()
                condiciones.append(lambda o, x=x, y=y: o.index(x) > o.index(y))
            elif m := re.fullmatch(r'(\w+) llegó justo antes que (\w+)\.', frase):
                x, y = m.groups()
                condiciones.append(lambda o, x=x, y=y: o.index(x) + 1 == o.index(y))
            elif m := re.fullmatch(r'(\w+) no llegó en último lugar\.', frase):
                x = m.group(1)
                condiciones.append(lambda o, x=x: o.index(x) != n - 1)
            elif m := re.fullmatch(r'(\w+) llegó en (\w+) lugar\.', frase):
                x, l = m.groups()
                k = n - 1 if l == 'último' else ORDINAL[l]
                self.assertNotEqual(k, posicion, 'una pista revela la respuesta')
                condiciones.append(lambda o, x=x, k=k: o.index(x) == k)
            else:
                self.fail(f'Frase no reconocida: {frase}')
            for nombre in re.findall(r'[A-ZÁÉÍÓÚ]\w+', frase):
                self.assertIn(nombre, nombres)
        self.assertTrue(condiciones)
        respuestas = {o[posicion] for o in permutations(nombres) if all(c(o) for c in condiciones)}
        self.assertEqual(len(respuestas), 1, f'respuesta no única: {consigna}')
        return respuestas.pop(), nombres

    def resolver_calendario(self, consigna):
        expr = '(anteayer|ayer|hoy|mañana|pasado mañana)'
        m = re.fullmatch(rf'Si {expr} (fue|es) (\w+), ¿qué día (fue|es) {expr}\?', consigna)
        self.assertIsNotNone(m, consigna)
        ref, verbo_ref, dia, verbo_preg, preg = m.groups()
        self.assertNotEqual(ref, preg)
        for e, v in ((ref, verbo_ref), (preg, verbo_preg)):
            self.assertEqual(v, 'fue' if e in ('ayer', 'anteayer') else 'es')
        self.assertIn(dia, DIAS)
        hoy = DIAS.index(dia) - DESPLAZAMIENTO[ref]
        destino = hoy + DESPLAZAMIENTO[preg]
        return DIAS[destino % 7], DIAS.index(dia) + DESPLAZAMIENTO[preg] - DESPLAZAMIENTO[ref]

    def resolver_adivinanza(self, consigna):
        self.assertRegex(consigna, r'^Adivinanza\. .+ ¿Qué soy\?$')
        encontradas = [s for frag, s in CLAVE.items() if frag in consigna]
        self.assertEqual(len(encontradas), 1, consigna)
        return encontradas[0]

    def resolver(self, ficha):
        if ficha['tipo'] == 'orden':
            return self.resolver_orden(ficha['consigna'])[0]
        if ficha['tipo'] == 'calendario':
            return self.resolver_calendario(ficha['consigna'])[0]
        return self.resolver_adivinanza(ficha['consigna'])

    # -------------------------------------------------- comprobación común
    def comprobar(self, reto, esperado, prohibidas=()):
        ficha = reto.publica()
        self.assertEqual(set(ficha), {'tipo', 'nivel', 'consigna', 'opciones'})
        self.assertEqual(json.loads(json.dumps(ficha)), ficha)
        self.assertNotRegex(json.dumps(ficha, ensure_ascii=False).lower(), PRIVADO)
        self.assertFalse(hasattr(reto, '__dict__'))
        consigna = ficha['consigna']
        self.assertLessEqual(len(consigna), 300)
        for frase in re.split(r'(?<=[.?])\s+', consigna):
            self.assertLessEqual(len(frase.split()), 20, frase)
        opciones = ficha['opciones']
        self.assertEqual(list(opciones), ['A', 'B', 'C'])
        self.assertTrue(all(type(v) is str and v.strip() == v and v for v in opciones.values()))
        self.assertEqual(len({normalizar(v) for v in opciones.values()}), 3)
        self.assertEqual(list(opciones.values()).count(esperado), 1)
        for letra, valor in opciones.items():
            resultado = reto.corregir(letra)
            self.assertEqual(set(resultado), {'correcta', 'pista'})
            self.assertIs(resultado['correcta'], valor == esperado)
            if valor == esperado:
                self.assertIsNone(resultado['pista'])
                continue
            pista = resultado['pista']
            self.assertTrue(pista.strip())
            self.assertNotRegex(pista, r'\d|\b[ABC]\b')
            self.assertFalse(menciona(pista, esperado), pista)
            for palabra in prohibidas:
                self.assertFalse(menciona(pista, palabra), pista)
        return next(k for k, v in opciones.items() if v == esperado)

    def prohibidas(self, ficha):
        if ficha['tipo'] == 'orden':
            return self.resolver_orden(ficha['consigna'])[1]
        if ficha['tipo'] == 'calendario':
            return DIAS
        return list(ficha['opciones'].values())

    # ------------------------------------------------------------ pruebas
    def test_invariantes_900(self):
        total = 0
        for tipo in ('orden', 'calendario', 'adivinanza'):
            for nivel in (1, 2, 3):
                posiciones = set()
                for semilla in range(100):
                    with self.subTest(tipo=tipo, nivel=nivel, semilla=semilla):
                        reto = logica.generar(tipo, nivel, semilla)
                        ficha = reto.publica()
                        self.assertEqual((ficha['tipo'], ficha['nivel']), (tipo, nivel))
                        self.assertEqual(ficha, logica.generar(tipo, nivel, semilla).publica())
                        esperado = self.resolver(ficha)
                        posiciones.add(self.comprobar(reto, esperado, self.prohibidas(ficha)))
                        if tipo != 'orden':
                            self.assertFalse(menciona(ficha['consigna'], esperado))
                        ficha['opciones']['A'] = 'otra'
                        self.assertNotEqual(reto.publica()['opciones']['A'], 'otra')
                        total += 1
                self.assertEqual(posiciones, {'A', 'B', 'C'})
        self.assertEqual(total, 900)

    def test_orden_por_nivel(self):
        for nivel, cantidad in ((1, 3), (2, 4), (3, 5)):
            clases, lugares = set(), set()
            for semilla in range(100):
                consigna = logica.generar('orden', nivel, semilla).publica()['consigna']
                _, nombres = self.resolver_orden(consigna)
                self.assertEqual(len(nombres), cantidad)
                self.assertEqual(nombres, sorted(nombres))
                lugares.add(re.search(r'¿Quién llegó en (\w+) lugar', consigna).group(1))
                for clase in ('antes que', 'después que', 'justo antes', 'no llegó', 'lugar.'):
                    if clase in consigna:
                        clases.add(clase)
            self.assertIn('después que', clases)
            if nivel == 1:
                self.assertEqual(lugares, {'primer', 'último'})
                self.assertEqual(clases, {'antes que', 'después que'})
            else:
                self.assertEqual(len(lugares), cantidad)
            if nivel == 3:
                self.assertTrue({'justo antes', 'no llegó'} <= clases)

    def test_orden_inverso_y_empates(self):
        nombres = ('Ana', 'Beto', 'Cami')
        directo = [('antes', 'Ana', 'Beto'), ('antes', 'Beto', 'Cami')]
        inverso = [('despues', 'Beto', 'Ana'), ('despues', 'Cami', 'Beto')]
        for pistas in (directo, inverso):
            for posicion, esperado in ((0, 'Ana'), (1, 'Beto'), (2, 'Cami')):
                consigna, solucion = logica._orden(nombres, pistas, posicion)
                self.assertEqual(solucion, esperado)
                self.assertEqual(self.resolver_orden(consigna)[0], esperado)
                otros = [n for n in nombres if n != solucion]
                reto = logica._armar('orden', 1, consigna, solucion, otros,
                                     logica._PISTA_ORDEN, Random(7))
                self.comprobar(reto, esperado, nombres)
        texto = logica._orden(nombres, inverso, 0)[0]
        self.assertIn('Beto llegó después que Ana.', texto)

        empate = [('antes', 'Ana', 'Cami'), ('antes', 'Beto', 'Cami')]
        with self.assertRaisesRegex(ValueError, 'empate'):
            logica._orden(nombres, empate, 0)
        self.assertEqual(logica._orden(nombres, empate, 2)[1], 'Cami')
        with self.assertRaisesRegex(ValueError, 'empate'):
            logica._orden(nombres, [], 0)
        with self.assertRaisesRegex(ValueError, 'contradicen'):
            logica._orden(nombres, [('antes', 'Ana', 'Beto'), ('despues', 'Ana', 'Beto')], 0)
        with self.assertRaisesRegex(ValueError, 'contradicen'):
            logica._orden(nombres, [('justo_antes', 'Ana', 'Beto'), ('justo_antes', 'Beto', 'Ana')], 0)
        invalidos = [
            (('Ana', 'Ana', 'Cami'), directo, 0),
            (('Ana', 'Beto'), directo, 0),
            (nombres, directo, 3),
            (nombres, directo, True),
            (nombres, [('antes', 'Ana', 'Ana')], 0),
            (nombres, [('antes', 'Ana', 'Zoe')], 0),
            (nombres, [('mejor', 'Ana', 'Beto')], 0),
            (nombres, [('lugar', 'Ana', 0)], 0),
        ]
        for args in invalidos:
            with self.subTest(args=args), self.assertRaises(ValueError):
                logica._orden(*args)

    def test_calendario_regresiones(self):
        casos = [
            ('domingo', 'hoy', 'mañana', 'lunes', 'Si hoy es domingo, ¿qué día es mañana?'),
            ('lunes', 'ayer', 'pasado mañana', 'jueves',
             'Si ayer fue lunes, ¿qué día es pasado mañana?'),
            ('lunes', 'hoy', 'ayer', 'domingo', 'Si hoy es lunes, ¿qué día fue ayer?'),
            ('sábado', 'hoy', 'pasado mañana', 'lunes', 'Si hoy es sábado, ¿qué día es pasado mañana?'),
            ('martes', 'hoy', 'anteayer', 'domingo', 'Si hoy es martes, ¿qué día fue anteayer?'),
            ('lunes', 'mañana', 'hoy', 'domingo', 'Si mañana es lunes, ¿qué día es hoy?'),
            ('viernes', 'pasado mañana', 'anteayer', 'lunes',
             'Si pasado mañana es viernes, ¿qué día fue anteayer?'),
        ]
        for dia, ref, preg, esperado, texto in casos:
            with self.subTest(texto=texto):
                consigna, solucion = logica._calendario(dia, ref, preg)
                self.assertEqual(consigna, texto)
                self.assertEqual(solucion, esperado)
                self.assertEqual(self.resolver_calendario(consigna)[0], esperado)
                otros = [d for d in DIAS if d not in (esperado, dia)][:2]
                reto = logica._armar('calendario', 3, consigna, solucion, otros,
                                     logica._PISTA_CALENDARIO, Random(3))
                self.comprobar(reto, esperado, DIAS)
        for args in (('Lunes', 'hoy', 'ayer'), ('lunes', 'hoy', 'hoy'),
                     ('lunes', 'anteanoche', 'hoy'), ('lunes', 'hoy', 'la semana que viene')):
            with self.assertRaises(ValueError):
                logica._calendario(*args)

    def test_calendario_cambio_de_semana(self):
        for nivel in (1, 2, 3):
            cruces, expresiones = 0, set()
            for semilla in range(100):
                consigna = logica.generar('calendario', nivel, semilla).publica()['consigna']
                _, indice = self.resolver_calendario(consigna)
                cruces += not 0 <= indice < 7
                expresiones.update(re.findall(r'(pasado mañana|anteayer|ayer|hoy|mañana)', consigna))
            self.assertGreater(cruces, 0, f'nivel {nivel} sin cambio de semana')
            esperadas = ({'hoy', 'mañana', 'ayer'}, {'hoy', 'pasado mañana', 'anteayer'},
                         set(DESPLAZAMIENTO))[nivel - 1]
            self.assertEqual(expresiones, esperadas)

    def test_banco_de_adivinanzas(self):
        banco = logica._ADIVINANZAS
        soluciones = [a.solucion for a in banco]
        self.assertGreaterEqual(len(banco), 12)
        self.assertEqual(len(set(soluciones)), len(banco))
        self.assertEqual(set(soluciones), set(CLAVE.values()))
        for nivel in (1, 2, 3):
            self.assertGreaterEqual(sum(a.nivel == nivel for a in banco), 4)
        for i, adiv in enumerate(banco):
            with self.subTest(solucion=adiv.solucion):
                self.assertEqual(len(adiv.pistas), 2)
                for pista in adiv.pistas:
                    self.assertRegex(pista, r'^[A-ZÁÉÍÓÚ¿].*\.$')
                    self.assertLessEqual(len(pista.split()), 20)
                    self.assertFalse(menciona(pista, adiv.solucion))
                self.assertFalse(menciona(adiv.ayuda, adiv.solucion))
                self.assertGreaterEqual(len(adiv.distractores), 4)
                self.assertEqual(len({normalizar(d) for d in adiv.distractores}), len(adiv.distractores))
                texto = ' '.join(adiv.pistas)
                for d in adiv.distractores:
                    self.assertNotEqual(normalizar(d), normalizar(adiv.solucion))
                    self.assertFalse(menciona(texto, d), d)
                reto = logica._armar_adivinanza(adiv, Random(i))
                ficha = reto.publica()
                self.assertEqual(ficha['nivel'], adiv.nivel)
                self.assertEqual(self.resolver_adivinanza(ficha['consigna']), adiv.solucion)
                self.comprobar(reto, adiv.solucion, list(ficha['opciones'].values()))

    def test_cobertura_vs_adivinanzas_distintas(self):
        # 100 semillas por nivel no equivalen a 100 adivinanzas: se cuentan textos distintos.
        distintas = {}
        for nivel in (1, 2, 3):
            vistas = {logica.generar('adivinanza', nivel, s).publica()['consigna'] for s in range(100)}
            soluciones = {self.resolver_adivinanza(c) for c in vistas}
            self.assertEqual(len(vistas), len(soluciones))
            distintas[nivel] = soluciones
        self.assertEqual([len(distintas[n]) for n in (1, 2, 3)], [5, 5, 5])
        self.assertEqual(len(set().union(*distintas.values())), len(logica._ADIVINANZAS))
        self.assertGreaterEqual(len(set().union(*distintas.values())), 12)

    def test_invalidos(self):
        for tipo in ('', 'Orden', 'cambios', 'serie', 'otro', None, [], True):
            with self.assertRaises(ValueError):
                logica.generar(tipo, 1, 0)
        for nivel in (0, 4, -1, True, False, 1.0, '2', None, []):
            with self.assertRaises(ValueError):
                logica.generar('orden', nivel, 0)
        for semilla in (True, False, 1.0, '1', None, []):
            with self.assertRaises(ValueError):
                logica.generar('calendario', 1, semilla)
        for tipo in ('orden', 'calendario', 'adivinanza'):
            reto = logica.generar(tipo, 2, 0)
            for opcion in ('', 'D', 'a', ' A', 'B ', 'AB', 'C\n', 0, True, None, [], {}):
                with self.assertRaises(ValueError):
                    reto.corregir(opcion)
        azar = Random(0)
        for distractores in (['lunes', 'martes'], ['Lunes', 'martes'], ['martes'], ['martes', '']):
            with self.assertRaises(ValueError):
                logica._armar('calendario', 1, 'x', 'lunes', distractores, 'Probá de nuevo.', azar)
        for pista in ('Es el lunes.', 'Elegí la B.', 'Sumá 2 días.'):
            with self.assertRaises(ValueError):
                logica._armar('calendario', 1, 'x', 'lunes', ['martes', 'jueves'], pista, azar)

    def test_ejemplos_publicos(self):
        ruta = Path(__file__).resolve().parent.parent / 'ejemplos' / 'logica_publica.json'
        with open(ruta, encoding='utf-8') as archivo:
            fichas = json.load(archivo)
        semillas = [('orden', 2, 2), ('calendario', 3, 0), ('adivinanza', 1, 2)]
        self.assertEqual(fichas, [logica.generar(*s).publica() for s in semillas])
        for ficha in fichas:
            self.assertEqual(set(ficha), {'tipo', 'nivel', 'consigna', 'opciones'})
            self.assertIn(self.resolver(ficha), ficha['opciones'].values())


if __name__ == '__main__':
    unittest.main()
