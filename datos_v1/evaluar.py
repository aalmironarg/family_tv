"""Evaluación local y finita, sin ajustes de pesos. Python 3.11."""
from pathlib import Path
import argparse, os, re, json, urllib.request, time, unicodedata, sys, hashlib
BASE=Path(__file__).resolve().parent
MODELS=['qwen2.5:3b','llama3.2:3b','qwen2.5:7b']
def normal(x):
    s=unicodedata.normalize('NFD',str(x).casefold())
    return re.sub(r'\s+',' ',''.join(c for c in s if not unicodedata.combining(c))).strip(' .!\n\t')
def score(r,x):
    if r['tarea'] in ['redaccion','pista','acertijo_crear','lectura_literal','acertijo_resolver']:
        return 'revision_humana'
    return 'exacta' if normal(x)==normal(r['respuesta']) else 'revisar_diferencia'
def query(model,prompt):
    body=dict(model=model,messages=[dict(role='user',content=prompt)],stream=False,options=dict(temperature=0,seed=101,num_ctx=2048,num_predict=120))
    req=urllib.request.Request('http://ollama:11434/api/chat',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=180) as resp:
        obj=json.load(resp)
    return obj['message']['content'].strip(),round(obj.get('total_duration',0)/1e9,3)
def run(folder,model,split,limit,ask=query):
    raw=(BASE/'datos'/(split+'_fichas.jsonl')).read_bytes()
    rows=[json.loads(line) for line in raw.splitlines()][:limit]
    folder.mkdir(exist_ok=True,parents=True)
    job=folder/(model.replace(':','-')+'_'+split+'_'+hashlib.sha256(raw).hexdigest()[:10])
    job.mkdir(exist_ok=True)
    counts={}; failed=0
    for row in rows:
        target=job/(row['id']+'.json')
        if target.exists():
            result=json.loads(target.read_text(encoding='utf8'))
        else:
            try:
                x,sec=ask(model,row['consigna'])
                result=dict(id=row['id'],modelo=model,consigna=row['consigna'],esperado=row['respuesta'],obtenido=x,segundos=sec,tarea=row['tarea'],resultado=score(row,x))
                temp=target.with_suffix('.tmp')
                temp.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
                temp.replace(target)
                print(row['id'],result['resultado'],sec,flush=True)
                failed=0
                if ask is query: time.sleep(2)
            except (OSError,KeyError,ValueError) as e:
                print('Pendiente',row['id'],e,file=sys.stderr,flush=True)
                failed+=1
                if failed>=3:break
                if ask is query:time.sleep(5)
                continue
        label=result['resultado']
        counts[label]=counts.get(label,0)+1
    counts['pendientes']=len(rows)-sum(counts.values())
    print(json.dumps(counts,ensure_ascii=False))
    (job/'resumen.json').write_text(json.dumps(counts,indent=2),encoding='utf8')
    return counts
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--modelo',choices=MODELS,default='qwen2.5:3b')
    p.add_argument('--particion',choices=['validation','test'],default='validation')
    p.add_argument('--limite',type=int,choices=range(1,61),default=60)
    a=p.parse_args()
    r=run(BASE/'resultados',a.modelo,a.particion,a.limite)
    sys.exit(1 if r['pendientes'] else 0)
