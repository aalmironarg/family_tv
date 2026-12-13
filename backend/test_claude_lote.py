import json
from pathlib import Path
import unittest
import httpx
from backend.claude_lote import generar


class Lotes(unittest.TestCase):
    def test_contrato(self):
        filas = json.loads(Path('ejemplos/lecturas.json').read_text())[6:9]
        def simular(req):
            self.assertEqual(req.url.host,'api.anthropic.com')
            self.assertNotIn('perfil',req.content.decode())
            return httpx.Response(200,json={'stop_reason':'end_turn','content':[
                {'type':'text','text':json.dumps(filas)}]})
        with httpx.Client(transport=httpx.MockTransport(simular)) as c:
            def pedir():
                return generar(c,'simulado','ficticia',1,'lectura')
            self.assertEqual(pedir(),filas)
            filas[0]['opciones'][1]=filas[0]['opciones'][0]
            with self.assertRaises(ValueError):
                pedir()
            filas.pop()
            with self.assertRaises(ValueError):
                pedir()
