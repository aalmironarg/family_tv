import json, tempfile
from evaluar import BASE,run,score,MODELS
from generar import validate
from pathlib import Path
items=[]
for split in ['train','validation','test']:
    fields=[json.loads(x) for x in (BASE/'datos'/f'{split}_fichas.jsonl').read_text(encoding='utf8').splitlines()]
    chats=[json.loads(x) for x in (BASE/'datos'/f'{split}.jsonl').read_text(encoding='utf8').splitlines()]
    assert len(chats)==len(fields)
    for f,c in zip(fields,chats):
        assert c['messages']==[{'role':'user','content':f['consigna']},{'role':'assistant','content':f['respuesta']}]
        assert f['split']==split
    items.extend(fields)
validate(items)
assert len(set(r['id'] for r in items))==600
assert score({'tarea':'serie','respuesta':'6'},'16')=='revisar_diferencia'
assert score({'tarea':'serie','respuesta':'6'},'-6')=='revisar_diferencia'
assert score({'tarea':'calendario','respuesta':'miércoles'},'Miercoles.')=='exacta'
assert not any('lápices, regala 5' in r['consigna'] or 'Tomás es más alto' in r['consigna'] for r in items)
with tempfile.TemporaryDirectory() as tmp:
    calls=[]
    def demo(m,q):
        assert q not in calls
        calls.append(q)
        return next(r['respuesta'] for r in items if r['consigna']==q),0
    for n in [3,7,7]:
        summary=run(Path(tmp),MODELS[0],'validation',n,demo)
        assert not summary['pendientes'] and len(calls)==n
print('OK: 600 registros, grupos separados, correspondencia, corrección y reanudación simulada.')
