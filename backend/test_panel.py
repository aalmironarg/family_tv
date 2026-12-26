import unittest, asyncio, secrets, hashlib
from backend import familia, panel, api
from backend.laboratorio import base_temporal, Cliente

class Panel(unittest.TestCase):
    def test_ciclo(self):
        with base_temporal() as dsn:
            llave=secrets.token_urlsafe(24)
            firma=hashlib.sha256(llave.encode()).hexdigest()
            def abrir():
                return Cliente(panel.crear(dsn,firma,familia.PREMIOS))
            c=abrir()
            def leer():
                return asyncio.run(c.solicitar('GET','/estado',headers=headers)).json()
            headers={'Authorization':'Bearer '+llave}
            self.assertEqual(c.get('/').status_code,200)
            self.assertEqual(c.get('/estado').status_code,401)
            self.assertEqual(c.put('/reglas',headers={'Authorization':'Bearer prueba'},json={}).status_code,401)
            tv=Cliente(api.crear_app(dsn,premios=familia.PREMIOS))
            pref='/perfiles/'+tv.post('/perfiles',json={'nivel':3}).json()['perfil']
            def nuevo():
                return tv.post(pref+'/retos',json={'tipo':'reading'}).json()['reto']
            anterior=nuevo()
            datos=leer()
            self.assertEqual(len(datos['perfiles']),1)
            def guardar():
                return c.put('/reglas',headers=headers,json=datos).status_code
            datos['datos']['premios']['reading']=61
            self.assertEqual(guardar(),422)
            datos['datos']['premios']['reading']=7
            self.assertEqual(guardar(),200)
            self.assertEqual(guardar(),409)
            c=abrir()
            self.assertEqual(leer()['datos']['premios']['reading'],7)
            for uid,valor in [(anterior,600),(nuevo(),420)]:
                for k in 'ABC':
                    r=tv.post(pref+'/retos/'+uid+'/responder',json={'opcion':k}).json()
                    if r['correcta']: break
                self.assertEqual(r['credito_s'],valor)
            self.assertEqual(leer()['perfiles'][0]['ganado'],1020)
