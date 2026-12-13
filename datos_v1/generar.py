"""Family TV • Python 3.10+ • Genera ejemplos sintéticos, sin servicios externos."""
import random, json, csv, re, datetime, itertools
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'datos'
OUT.mkdir(exist_ok=True)
rng=random.Random(101)
splits=['train','validation','test']
rows=[]
def put(s,k,age,prompt,resp,key,ref='',args=(),context=''):
    rows.append(dict(split=s,tarea=k,edad=age,grupo=f'{k.split("_")[0]}-{key}',consigna=prompt,respuesta=str(resp),referencia=str(ref),datos=list(args),texto=context))
days='lunes martes miércoles jueves viernes sábado domingo'.split()
names=['Mar','Nico','Teo','Luz','Ema','Benja','Sol','Malena','Bruno','Pedro','Rita','Nina','Ciro','Dante','Lola','Mora','Alma','Lara','Rocío','Elías','Olivia','Simón','Paz','León','Mateo','Laura','Julio','Diana','Leo','Aurora']
objects=['figuritas','bolitas','monedas','semillas','botones','sobres','globos','caracoles','imanes','sellos','postales','piedritas','canicas','cuentas','autitos']
def sample(pool):
    return rng.sample(list(pool),60)
def cases(pool):
    for i,x in enumerate(pool):
        j=0 if i<48 else 1 if i<54 else 2
        yield i,splits[j],j,x
used={(12,5,3),(16,9,4),(8,3,2)}
def triples():
    values=sample((a,b,c) for a in range(6,26) for b in range(2,min(11,a)) for c in range(2,10) if b!=c and (a,b,c) not in used)
    used.update(values)
    return values
for i,s,j,(a,b,c) in cases(triples()):
    obj=objects[i%15]; n=names[i%30]; ref=a-b+c
    q=[f'{n} tiene {a} {obj}, regala {b} y recibe {c}. ¿Cuántos objetos tiene ahora?',
       f'En una caja hay {a} {obj}. Sacan {b} y agregan {c}. ¿Cuántos objetos quedan dentro?',
       f'De un grupo de {a} {obj}, {n} separó {b} y sumó {c} al grupo restante. ¿Cuántos hay ahora en ese grupo?'][j]
    put(s,'cambios','7-9',q+' Respondé solo con el número.',ref,i,ref,(a,b,c))
for i,s,j,(a,b,c) in cases(triples()):
    obj=objects[i%15]; n=names[i%30]
    q=[f'Escribí una pregunta para la tele. Usá {obj}. Cantidad inicial {a}, se quitan {b} y se agregan {c}.',
       f'Convertí en un problema corto estos cambios en la cantidad de {obj}. Inicio {a}, salida {b}, entrada {c}.',
       f'Inventá una consigna breve sobre {obj} para primaria que represente {a} − {b} + {c}.'][j]
    resp=[f'{n} juntó {a} {obj}. Regaló {b} y le dieron {c} más. ¿Cuántos objetos tiene ahora?',
          f'Había {a} {obj} en la mesa. Retiraron {b} y pusieron {c} más. ¿Cuántos objetos hay ahora?',
          f'En una bolsa había {a} {obj}. {n} sacó {b} y agregó {c}. ¿Cuántos objetos quedaron en la bolsa?'][i%3]
    put(s,'redaccion','7-9',q+' Conservá las cifras y omití la solución.',resp,i,a-b+c,(a,b,c))
for i,s,j,(d,q,c,sign) in cases(sample((d,q,c,sign) for d in range(2,10) for q in range(3,11) for c in range(2,q) for sign in [-1,1] if (d*q,d,c) not in [(24,4,2),(30,5,2)])):
    a=d*q; obj=objects[i%15]
    op=f'se agregan {c} a cada' if sign==1 else f'se sacan {c} de cada'
    p=[f'Se distribuyen {a} {obj} por igual en {d} cajas. Luego {op} caja. ¿Cuántos objetos quedan por caja?',
       f'Hay {d} bolsas con la misma cantidad de objetos, {a} {obj} en total. Si {op} bolsa, ¿cuántos objetos habrá en cada una?',
       f'Para armar {d} paquetes iguales usamos en total {a} {obj}. Después {op} paquete. ¿Cuántos objetos tiene un solo paquete al final?'][j]
    put(s,'reparto','8-10',p+' Respondé solo con el número.',q+sign*c,i,q+sign*c,(a,d,sign*c))
for i,s,j,(a,b,c) in cases(sample(x for x in itertools.product(range(2,12),range(2,10),range(2,10)) if x!=(6,3,4))):
    p=[f'Calculá {a} + {b} × {c}.',f'¿Cuánto da {a} + {b} × {c}?',f'Resolvé respetando la prioridad de las operaciones. {a} + {b} × {c}.'][j]
    put(s,'prioridad','9-12',p+' Devolvé solo el resultado.',a+b*c,i,a+b*c,(a,b,c))
for i,s,j,(a,b) in cases(sample((a,b) for a in range(20,90) for b in range(11,a) if a%10<b%10 and (a,b)!=(42,17) and a-b!=10 and a-b!=b)):
    bad=a-b+10
    p=[f'Para {a} − {b} me dio {bad}.',f'Anoté {a} − {b} = {bad}.',f'Al quitar {b} de {a}, obtuve {bad}.'][j]
    resp=[f'Revisá las unidades. ¿Cómo podés cambiar una decena de {a} por diez unidades antes de restar?',
          f'Probá sumar {b} a tu respuesta. ¿Volvés a {a}? Si te pasás, revisá las decenas.',
          f'Dibujá {a} con barras de diez y puntos sueltos. Cambiá una barra por diez puntos y probá quitar {b}.'][i%3]
    put(s,'pista','7-9',p+' Dame una pista sin decir el resultado.',resp,i,a-b,(a,b,bad))
for i,s,j,(start,delta) in cases(sample((d,n) for d in range(7) for n in range(-6,13) if n and n%7 and (d,n) not in [(1,2),(3,3)])):
    when=f'dentro de {delta} días' if delta>1 else 'mañana' if delta==1 else 'ayer' if delta==-1 else f'hace {-delta} días'
    verb='será' if delta>0 else 'fue'
    p=[f'Hoy es {days[start]}. ¿Qué día {verb} {when}?',
       f'Si hoy es {days[start]}, ¿qué día de la semana {verb} {when}?',
       f'El calendario marca que hoy es {days[start]}. ¿Qué día {verb} {when}?'][j]
    put(s,'calendario','7-10',p+' Escribí solo el día.',days[(start+delta)%7],i,days[(start+delta)%7],(start,delta))
for i,s,j,(a,b,c) in cases(sample(itertools.combinations(names,3))):
    pos=i%3
    desc=[f'{a} llegó antes que {b}. {c} llegó después de {b}.',
          f'{b} llegó después de {a} y antes de {c}.',
          f'{c} llegó después de {b}. A su vez, {b} llegó después de {a}.'][j]
    ask=['en primer lugar','en segundo lugar','en último lugar'][pos]
    put(s,'orden','7-10',desc+f' ¿Quién llegó {ask}? Escribí solo el nombre.',(a,b,c)[pos],i,(a,b,c)[pos],(a,b,c,pos))
for i,s,j,(a,k) in cases(sample(itertools.product(range(2,22),range(2,9)))):
    seq=[a+k*n for n in range(5)]
    p=['Sumá siempre lo mismo','Avanzá en saltos iguales','La diferencia entre términos consecutivos es constante'][j]
    put(s,'serie','7-10',p+'. '+', '.join(map(str,seq[:4]))+', ¿qué número sigue? Respondé solo con el número.',seq[-1],i,seq[-1],seq[:4])

stories="""En el muelle, Maia ató la canoa. Después, Raúl llevó los remos al galpón.|¿Quién ató la canoa?|Maia|Raúl llevó los remos al galpón|la canoa era azul
Alba guardó un mapa en la mochila. Su hermano llevó agua para la caminata.|¿Qué guardó Alba en la mochila?|Un mapa|su hermano llevó agua|la caminata duró una hora
La cometa de Juan cayó en un árbol. Pilar la bajó con una vara.|¿Con qué bajó Pilar la cometa?|Con una vara|la cometa cayó en un árbol|el árbol era un lapacho
Un carpincho cruzó el sendero. Desde el puente, Eva lo vio entrar al estero.|¿Desde dónde miraba Eva?|Desde el puente|el carpincho entró al estero|el carpincho iba con sus crías
Tina horneó pan por la mañana. A la tarde llevó dos panes al club.|¿Cuándo horneó el pan?|Por la mañana|Tina llevó dos panes al club|el pan tenía semillas
La orquesta ensayó en la plaza. El ensayo terminó cuando se apagaron las luces.|¿Dónde ensayó la orquesta?|En la plaza|se apagaron las luces|faltaba el director
Ariel plantó albahaca en una lata. Cada mañana revisa si la tierra está húmeda.|¿Qué plantó Ariel?|Albahaca|Ariel usa una lata|la planta ya tiene flores
La abuela dejó las llaves en un plato. El gato dormía junto a la ventana.|¿Dónde dejó las llaves la abuela?|En un plato|el gato dormía junto a la ventana|el gato era gris
Iris eligió un libro de piratas. Lo devolvió el viernes y se llevó uno de viajes.|¿Cuándo devolvió el libro de piratas?|El viernes|Iris se llevó un libro de viajes|Iris pagó una multa
El colectivo llegó al mediodía. Paula subió con un bolso y una guitarra.|¿Qué instrumento llevaba Paula?|Una guitarra|el colectivo llegó al mediodía|Paula viajó sola
Matías pintó una luna en la pared. Clara agregó tres estrellas amarillas.|¿Quién pintó la luna?|Matías|Clara agregó tres estrellas|la pared era blanca
Para el picnic, Isa preparó jugo de naranja. Omar puso los vasos sobre un mantel.|¿De qué fruta era el jugo?|Naranja|Omar puso los vasos sobre el mantel|había cuatro vasos
En la feria, Julián cambió una historieta por un rompecabezas. Después volvió en bicicleta.|¿Qué recibió Julián a cambio de su historieta?|Un rompecabezas|Julián volvió en bicicleta|el rompecabezas tenía cien piezas
El martes, Inés sembró porotos. El domingo encontró el primer brote.|¿Qué día apareció el primer brote que vio Inés según el relato?|El domingo|Inés sembró porotos el martes|Inés regó con agua de lluvia
La banda viajó a Goya. En el teatro, Renata afinó su violín antes de tocar.|¿A qué ciudad viajó la banda?|Goya|Renata afinó su violín|las entradas se agotaron
La pelota rodó bajo el banco. Una nena la sacó con una escoba y siguió jugando.|¿Qué usó la nena para sacar la pelota?|Una escoba|la pelota rodó bajo el banco|el partido terminó empatado
Santi dejó el bote junto a un sauce. Caminó hasta la orilla para mirar las garzas.|¿Junto a qué árbol quedó el bote?|Un sauce|Santi miró las garzas|las garzas estaban volando
Marina cosió un botón en su abrigo. Guardó la aguja en una caja roja.|¿Dónde guardó Marina la aguja?|En una caja roja|Marina cosió un botón|el abrigo era nuevo
El tren salió de la estación al amanecer. René buscó su asiento en el segundo vagón.|¿En qué vagón buscó René su asiento?|En el segundo vagón|el tren salió al amanecer|René viajaba a la costa
En el taller, Violeta armó una repisa. Para medir las tablas usó una cinta amarilla.|¿Qué armó Violeta?|Una repisa|la cinta era amarilla|la repisa tenía tres estantes""".replace("¿Qué día apareció el primer brote que vio Inés según el relato?","¿Qué día encontró Inés el primer brote?").splitlines()
for i,line in enumerate(stories):
    s=splits[0 if i<16 else 1 if i<18 else 2]
    story,q,ans,true,false=line.split('|')
    for k,question,answer in [('literal',q+' Respondé con una frase breve.',ans),('si',f'¿El texto indica que {true}? Respondé sí o no.','Sí'),('no',f'¿El texto indica que {false}? Respondé sí o no.','No')]:
        put(s,'lectura_'+k,'7-9',f'Leé este cuento. «{story}» {question}',answer,i,answer,context=story)
clues="""paraguas|Me abrís cuando llueve y tengo varillas que sostienen mi tela. ¿Qué soy?
tijera|Tengo dos hojas que cortan y dos aros para los dedos. ¿Qué soy?
bicicleta|Tengo dos ruedas y avanzo cuando movés los pedales. ¿Qué soy?
libro|Tengo lomo y muchas páginas. Podés leerme sin enchufarme. ¿Qué soy?
semáforo|Tengo tres luces de colores y ordeno el tránsito. ¿Qué soy?
luna|Giro alrededor de la Tierra y a veces parezco una medialuna. ¿Qué soy?
peine|Tengo una fila de dientes que desenreda tu pelo. ¿Qué soy?
heladera|Tengo estantes y mantengo la comida fría en la cocina. ¿Qué soy?
espejo|Te muestro tu cara y copio cada gesto sin hablar. ¿Qué soy?
guitarra|Suelo tener seis cuerdas y una caja de madera que suena. ¿Qué soy?
queso|Nazco de la leche y a veces tengo agujeros. ¿Qué soy?
zanahoria|Soy una raíz naranja y mis hojas asoman de la tierra. ¿Qué soy?
tren|Viajo sobre rieles y llevo vagones. ¿Qué soy?
llave|Entro en una cerradura y giro para abrir la puerta. ¿Qué soy?
puente|Uno dos orillas y podés cruzarme sin mojarte. ¿Qué soy?
escoba|Tengo un palo largo y barro las migas del piso. ¿Qué soy?
miel|Soy dulce, dorada y me fabrican las abejas. ¿Qué soy?
caracol|Dejo un camino brillante y llevo mi casa en espiral. ¿Qué soy?
murciélago|Soy un mamífero que vuela y duermo cabeza abajo. ¿Qué soy?
pingüino|Soy un ave que nada muy bien y usa sus alas como aletas. ¿Qué soy?
jirafa|Mi cuello es larguísimo y mi piel tiene manchas marrones. ¿Qué soy?
sandía|Tengo cáscara verde y pulpa roja con mucha agua. ¿Qué soy?
pelota|Soy redonda, reboto y me patean para hacer goles. ¿Qué soy?
sacapuntas|Tengo una cuchilla pequeña y afilo lápices al girarlos. ¿Qué soy?
almohada|Soy blandita y sostengo tu cabeza cuando dormís en la cama. ¿Qué soy?
arcoíris|Soy un arco de colores que aparece cuando el sol ilumina gotas de lluvia. ¿Qué soy?
tenedor|Tengo varios dientes y pincho la comida en tu plato. ¿Qué soy?
vela|Tengo una mecha y mi cuerpo de cera se acorta al dar luz. ¿Qué soy?
puerta|Tengo bisagras y una manija para pasar de una habitación a otra. ¿Qué soy?
cebra|Me parezco a un caballo y llevo rayas blancas y negras. ¿Qué soy?""".replace('parezco una medialuna','parezco una sonrisa').splitlines()
for i,line in enumerate(clues):
    s=splits[0 if i<24 else 1 if i<27 else 2]
    obj,clue=line.split('|')
    put(s,'acertijo_crear','7-9',f'Inventá una adivinanza sobre «{obj}» en hasta 20 palabras. Incluí dos pistas sin nombrar la solución.',clue,i,obj)
    put(s,'acertijo_resolver','7-9',f'Resolvé con una palabra. {clue}',obj,i,obj)
def validate(rows):
    groups={}; seen=set()
    for r in rows:
        k=r['tarea']; v=r['datos']; a=r['respuesta']; ref=r['referencia']; p=r['consigna']
        assert p not in seen and a and p.strip() and ref
        seen.add(p)
        assert groups.setdefault(r['grupo'],r['split'])==r['split']
        if k in ['cambios','redaccion']:
            assert int(ref)+v[1]==v[0]+v[2]
            if k=='redaccion':assert list(map(int,re.findall(r'\d+',a)))==v and a.endswith('?')
        if k=='pista':
            assert int(ref)+v[1]==v[0] and v[2]!=int(ref) and ref not in re.findall(r'\d+',a)
        if k=='reparto':assert (int(ref)-v[2])*v[1]==v[0]
        if k=='prioridad':assert int(ref)==v[0]+sum([v[1]]*v[2])
        if k=='calendario': assert days[(datetime.date(2024,1,1)+datetime.timedelta(days=sum(v))).weekday()]==ref
        if k=='orden': assert len(set(v[:3]))==3 and ref==v[v[3]]
        if k=='serie': assert len(set(y-x for x,y in zip(v,v[1:]+[int(ref)])))==1
        if k=='acertijo_crear':assert len(a.split())<=20 and ref not in a.lower()
        if k not in ('redaccion','pista','acertijo_crear'):assert a==ref
    assert Counter(r['split'] for r in rows)==dict(train=480,validation=60,test=60)
if __name__=='__main__':
    validate(rows)
    rng.shuffle(rows)
    enc=lambda obj:json.dumps(obj,ensure_ascii=False)
    for s in splits:
        sub=[r for r in rows if r['split']==s]
        chats=[]
        for i,r in enumerate(sub,1):
            r['id']=f'{s}-{i:03d}'
            chats.append(dict(messages=[dict(role='user',content=r['consigna']),dict(role='assistant',content=r['respuesta'])]))
        for name,data in [(s,chats),(s+'_fichas',sub)]:
            (OUT/(name+'.jsonl')).write_text(''.join(enc(x)+'\n' for x in data),encoding='utf8')
        print(s,len(sub))
    with (OUT/'revision.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(['ID','Partición','Edad orientativa','Tarea','Consigna','Respuesta objetivo','Clave para el adulto','Revisión','Observaciones'])
        for r in sorted(rows,key=lambda x:x['id']):
            w.writerow([r['id'],r['split'],r['edad'],r['tarea'],r['consigna'],r['respuesta'],r['referencia'],'pendiente',''])
