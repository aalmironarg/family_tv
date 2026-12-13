# Family TV

Family TV propone que los chicos resuelvan desafíos de matemática, lógica o lectura antes de abrir una aplicación en Android TV. La familia podrá elegir las aplicaciones visibles y definir horarios y límites de uso.

**Disponible hoy** · Seis tipos de reto en dos motores de Python, tres niveles y 600 ejemplos sintéticos. Los motores se prueban sin red. La [API experimental](backend/README.md) integra FastAPI y PostgreSQL en el laboratorio local.

**Piloto Android TV 0.3.0** · [Guía de compilación y uso](android/README.md). La aplicación independiente incluye retos sin conexión, seis fábulas, PIN de ajustes, galería y prueba de señal del micrófono. Se compiló para API 34. Faltan pruebas en el equipo físico. YouTube y el saldo del servidor no están conectados al piloto.

[Arquitectura](docs/ARQUITECTURA.md) · [Tablero de tareas](docs/TAREAS.md) · [Datos educativos](datos_v1/LEEME.md) · [Estado](ESTADO.md)

## Probar el motor

Usá Python 3.11 o posterior desde la raíz del repositorio. En Windows podés sustituir `python3` por `python`.

```bash
python3 -B -m familytv.demo
python3 -B -m unittest discover -s tests -v
python3 -B datos_v1/pruebas.py
```

La demo matemática imprime [tres ejemplos](ejemplos/retos_publicos.json). También podés ver [ejemplos de lógica](ejemplos/logica_publica.json) y [criterios educativos](docs/LOGICA.md). Las pruebas recorren 900 combinaciones por motor, además de las regresiones. Las 300 combinaciones de adivinanzas se basan en 15 textos distintos.

## Jugar con el saldo simulado

En Linux x86-64, prepará el entorno según la [guía del backend](backend/README.md) y ejecutá desde la raíz lo siguiente.

    .venv/bin/python -B -m backend.demo

Elegí nivel y reto. Una respuesta incorrecta ofrece una pista. Cada acierto suma cinco minutos. La opción 7 consume cinco minutos simulados y 0 permite salir. La base temporal se descarta al terminar.

## Arquitectura

Verde indica motores disponibles, ámbar indica prototipos probados en laboratorio y azul con línea discontinua indica trabajo pendiente.

```mermaid
flowchart TD
    subgraph cliente["Android TV · previsto"]
        tv["Family TV · Kotlin"]
        cache["Retos sin conexión"]
        art["Modo museo"]
        apps["Apps de entretenimiento"]
        tv --> cache
        tv --> art
        tv -->|Acceso sujeto a validación| apps
    end
    subgraph servidor["Servidor local · Proxmox y Docker"]
        api["API · FastAPI"]
        motor["Matemática y lógica · Python"]
        reglas["Perfiles y saldo simulado"]
        voz["Lectura oral · Whisper"]
        db[("PostgreSQL")]
        api -->|Generar y corregir| motor
        api -->|Autorizar sesión| reglas
        api -->|Transcribir en memoria| voz
        reglas --> db
    end
    panel["Panel parental"] -->|Políticas| api
    tv <-->|Ficha y respuesta| api
    classDef actual fill:#D1FAE5,stroke:#087964,color:#064E3B,stroke-width:2px
    classDef previsto fill:#EFF6FF,stroke:#3766A8,color:#17365E,stroke-dasharray:5 3
    class motor actual
    classDef piloto fill:#FEF3C7,stroke:#92400E,color:#78350F,stroke-width:2px
    class api,reglas,db piloto
    class tv,cache,art,apps,voz,panel previsto
```

El [diseño detallado](docs/ARQUITECTURA.md) explica cómo se separan las respuestas privadas, la evaluación opcional con Ollama y el futuro registro de minutos.

## Uso de la biblioteca

```python
from familytv.motor import generar

reto = generar('reparto', 2, 42)
ficha_tv = reto.publica()
veredicto = reto.corregir('B')
```

Conservá `reto` en el ámbito privado. Enviá a la TV únicamente `ficha_tv`. Cada llamada a `publica()` crea un diccionario nuevo con opciones independientes. La semilla se usa durante la generación y no se guarda en el reto.

La solución privada queda excluida de la representación del objeto. Evitá serializar el objeto completo, incluso mediante `dataclasses.asdict()`, porque sus campos privados contienen información de corrección.

`corregir()` acepta exclusivamente las cadenas exactas `A`, `B` y `C`. Una elección válida devuelve `correcta` como booleano y `pista` como texto de reintento o `None` al acertar. Una entrada inválida genera `ValueError`.

## Generación

| Tipo | Operación |
| --- | --- |
| `cambios` | Quitar una cantidad y agregar otra |
| `serie` | Completar una secuencia con incremento constante |
| `reparto` | Dividir en partes iguales y aplicar un cambio por persona |

Los niveles enteros 1, 2 y 3 aumentan los rangos de generación. Los límites base elegidos son 10, 30 y 100 respectivamente. Las series pueden superar esos límites al avanzar. Son parámetros iniciales sujetos a revisión pedagógica.

La semilla debe ser un entero. Se admiten cero y enteros negativos. Los booleanos se rechazan tanto para el nivel como para la semilla. Cada generación usa una instancia local de `Random` para reproducir los ejercicios en el mismo entorno.

## Pruebas

```bash
python3 -B -m unittest discover -s tests -v
```

La batería recorre 100 semillas por cada combinación de tipo y nivel, para un total de 900 casos generados. Reconstruye las operaciones a partir del texto público y compara cada alternativa con el resultado calculado independientemente.

También contempla la reproducibilidad, las posiciones variables, los distractores distintos, las divisiones exactas, la concordancia, las entradas inválidas, el aislamiento de la ficha pública y las pistas sin respuestas explícitas.

Las regresiones específicas usan los mismos constructores internos del generador para fijar los operandos y contrastarlos con resultados conocidos.

- 12 − 5 + 3 = 10
- 24 ÷ 4 − 2 = 4
- 30 ÷ 5 + 2 = 8
