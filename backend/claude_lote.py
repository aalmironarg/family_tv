"""Generación editorial opcional. No se invoca desde las rutas de la TV."""
from pathlib import Path
import argparse
import json
import os
import time
import httpx
from pydantic import BaseModel, ConfigDict, Field


class Borrador(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, str_strip_whitespace=True)
    nivel: int = Field(ge=1, le=3)
    titulo: str = Field(min_length=1, max_length=28)
    texto: str = Field(min_length=1, max_length=185)
    pregunta: str = Field(min_length=1, max_length=85)
    opciones: list[str] = Field(min_length=3, max_length=3)
    correcta: int = Field(ge=0, le=2)
    pista: str = Field(min_length=1, max_length=110)


def generar(cliente, modelo, clave, nivel, tipo):
    if tipo not in ('lectura', 'acertijo') or nivel not in (1, 2, 3):
        raise ValueError('Parámetros inválidos')
    mensaje = (f'Escribí tres actividades infantiles originales de tipo {tipo}, nivel {nivel} '
               'de 3, en español rioplatense. Sin datos personales. Una única respuesta '
               'inequívoca, índice desde cero. Opciones distintas de hasta 16 caracteres. '
               'Pista sin solución. Devolvé solo un array JSON de tres objetos con este esquema: '
               + json.dumps(Borrador.model_json_schema()))
    r = cliente.post('https://api.anthropic.com/v1/messages',
        headers={'x-api-key': clave, 'anthropic-version': '2023-06-01'},
        json={'model': modelo, 'max_tokens': 1600, 'messages':[{'role':'user','content':mensaje}]})
    r.raise_for_status()
    data = r.json()
    if data['stop_reason'] != 'end_turn':
        raise ValueError('Respuesta incompleta')
    filas = json.loads(''.join(b['text'] for b in data['content'] if b['type']=='text'))
    if not isinstance(filas, list) or len(filas)!=3:
        raise ValueError('Lote inválido')
    lote = [Borrador.model_validate(f) for f in filas]
    for f in lote:
        if (f.nivel != nivel or len({o.casefold() for o in f.opciones})!=3
                or not all(1<=len(o)<=16 for o in f.opciones)):
            raise ValueError('Revisar opciones y nivel')
    if len({f.texto.casefold() for f in lote})!=3:
        raise ValueError('Duplicados')
    return [f.model_dump() for f in lote]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('tipo', choices=['lectura','acertijo'])
    parser.add_argument('nivel', type=int, choices=[1,2,3])
    parser.add_argument('--autorizar-consumo', action='store_true', required=True)
    args = parser.parse_args()
    with httpx.Client(timeout=40, trust_env=False, follow_redirects=False) as cliente:
        lote = generar(cliente, os.environ['ANTHROPIC_MODEL'], os.environ['ANTHROPIC_API_KEY'], args.nivel, args.tipo)
    carpeta = Path('resultados/pendientes')
    carpeta.mkdir(parents=True, exist_ok=True)
    with (carpeta/f'{args.tipo}-{time.time_ns()}.json').open('x') as salida:
        json.dump(lote, salida, ensure_ascii=False, indent=2)
