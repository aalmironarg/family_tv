import json
import re
import unittest
from random import Random

from familytv import motor


class PruebasMotor(unittest.TestCase):
    def resolver(self, ficha):
        texto = ficha['consigna']
        numeros = list(map(int, re.findall(r'\d+', texto)))
        for cantidad, palabra in re.findall(r'(\d+) (fichas?)\b', texto):
            self.assertEqual(palabra, 'ficha' if int(cantidad) == 1 else 'fichas')
        if ficha['tipo'] == 'cambios':
            self.assertRegex(texto, r'hay \d+ fichas?\. Sacás \d+ fichas? y después agregás \d+ fichas?\.')
            inicial, salen, llegan = numeros
            self.assertTrue(0 < salen <= inicial)
            self.assertGreater(llegan, 0)
            return inicial + llegan - salen
        if ficha['tipo'] == 'serie':
            self.assertIn('aumenta siempre lo mismo', texto)
            a, b, c, d = numeros
            self.assertGreater(b, a)
            self.assertEqual(b - a, c - b)
            self.assertEqual(c - b, d - c)
            return 2 * d - c
        self.assertRegex(texto, r'en partes iguales entre \d+ personas\.')
        total, personas, cambio = numeros
        self.assertGreaterEqual(personas, 2)
        cuota, resto = divmod(total, personas)
        self.assertEqual(resto, 0)
        self.assertGreater(cambio, 0)
        self.assertRegex(texto, r'cada persona (recibe|entrega) \d+ fichas?\.')
        return cuota + cambio if 'persona recibe' in texto else cuota - cambio

    def comprobar(self, reto, esperado):
        ficha = reto.publica()
        self.assertEqual(set(ficha), {'tipo', 'nivel', 'consigna', 'opciones'})
        self.assertEqual(json.loads(json.dumps(ficha)), ficha)
        self.assertNotRegex(ficha['consigna'].lower(), r'solución|respuesta|semilla|correcta|clave|referencia')
        opciones = ficha['opciones']
        self.assertEqual(list(opciones), ['A', 'B', 'C'])
        self.assertEqual(len(set(opciones.values())), 3)
        self.assertTrue(all(type(n) is int and n >= 0 for n in opciones.values()))
        self.assertIn(esperado, opciones.values())
        for letra, valor in opciones.items():
            resultado = reto.corregir(letra)
            self.assertEqual(set(resultado), {'correcta', 'pista'})
            self.assertIs(resultado['correcta'], valor == esperado)
            if valor == esperado:
                self.assertIsNone(resultado['pista'])
            else:
                self.assertTrue(resultado['pista'].strip())
                self.assertNotRegex(resultado['pista'], r'\d|\b[ABC]\b')
        return next(k for k, v in opciones.items() if v == esperado)

    def test_invariantes(self):
        for tipo in ('cambios', 'serie', 'reparto'):
            for nivel in (1, 2, 3):
                posiciones = set()
                for semilla in range(100):
                    with self.subTest(tipo=tipo, nivel=nivel, semilla=semilla):
                        reto = motor.generar(tipo, nivel, semilla)
                        ficha = reto.publica()
                        self.assertEqual((ficha['tipo'], ficha['nivel']), (tipo, nivel))
                        self.assertEqual(ficha, motor.generar(tipo, nivel, semilla).publica())
                        posiciones.add(self.comprobar(reto, self.resolver(ficha)))
                        ficha['opciones']['A'] = -1
                        self.assertGreaterEqual(reto.publica()['opciones']['A'], 0)
                self.assertEqual(posiciones, {'A', 'B', 'C'})

    def test_regresiones(self):
        casos = [('cambios', motor._cambios(12, 5, 3), 10),
                 ('reparto', motor._reparto(24, 4, -2), 4),
                 ('reparto', motor._reparto(30, 5, 2), 8)]
        for tipo, datos, esperado in casos:
            reto = motor._armar(tipo, 2, datos, Random(42))
            self.assertEqual(self.resolver(reto.publica()), esperado)
            self.comprobar(reto, esperado)

    def test_invalidos(self):
        for tipo in ('', 'Serie', 'otro', None, [], True):
            with self.assertRaises(ValueError):
                motor.generar(tipo, 1, 0)
        for nivel in (0, 4, -1, True, False, 1.0, '2', None, []):
            with self.assertRaises(ValueError):
                motor.generar('serie', nivel, 0)
        for semilla in (True, False, 1.0, '1', None, []):
            with self.assertRaises(ValueError):
                motor.generar('serie', 1, semilla)
        reto = motor.generar('serie', 1, 0)
        for opcion in ('', 'D', 'a', ' A', 'B ', 'AB', 'C\n', 0, True, None, [], {}):
            with self.assertRaises(ValueError):
                reto.corregir(opcion)
