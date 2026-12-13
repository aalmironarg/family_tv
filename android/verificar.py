from pathlib import Path
import json
import struct
import subprocess
import zipfile
from collections import Counter

apk = Path('build/FamilyTV.apk')
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    assert len(z.namelist()) == len(set(z.namelist()))
    assert not any(n.endswith(('.p12','.pem','.key','.jks')) for n in z.namelist())
    assert b'Lar/familytv/piloto/Home;' in z.read('classes.dex')
    for item in z.infolist():
        if item.compress_type == 0:
            z.fp.seek(item.header_offset+26)
            assert (item.header_offset+30+sum(struct.unpack('<HH',z.fp.read(4)))) % 4 == 0
    fichas = json.loads(z.read('assets/practica.json'))
    claves = json.loads(z.read('assets/correccion.json'))
    assert len(fichas) == len(claves)
    for f, (respuesta,pista) in zip(fichas,claves):
        assert not {'pista','correcta','solucion','semilla'}.intersection(f)
        assert len(f['opciones']) == len(set(f['opciones'])) == 3
        assert respuesta in range(3) and pista.strip()
    print(Counter(f['tipo'] for f in fichas))
    assert len({(f['nivel'],f['tipo']) for f in fichas}) == 21
info = subprocess.check_output(['build/aapt2','dump','badging',str(apk)],text=True)
assert "leanback-launchable-activity: name='ar.familytv.piloto.Home'" in info
assert "targetSdkVersion:'34'" in info
assert "uses-feature-not-required: name='android.hardware.microphone'" in info
assert "uses-feature-not-required: name='android.hardware.touchscreen'" in info
assert 'android.permission.INTERNET' not in info
print('Paquete y contenido de práctica verificados')
