# Motor de lógica y acertijos

[Estado](../ESTADO.md) · [Tablero](TAREAS.md)

`familytv/logica.py` usa la misma API que `familytv/motor.py`. Funciona con Python 3.11 y la biblioteca estándar, sin red y sin modelo de lenguaje. Todos los textos y nombres son sintéticos.

## Uso

```python
from familytv.logica import generar

reto = generar('calendario', 3, 0)  # tipo, nivel 1 a 3, semilla entera
reto.publica()   # {'tipo', 'nivel', 'consigna', 'opciones': {'A', 'B', 'C'}}
reto.corregir('B')  # {'correcta': bool, 'pista': None o texto de reintento}
```

- Tipos válidos: `orden`, `calendario` y `adivinanza`. Si el tipo, el nivel o la semilla no son válidos, o si la opción no es exactamente `'A'`, `'B'` o `'C'`, se lanza `ValueError`.
- La ficha pública solo trae `tipo`, `nivel`, `consigna` y `opciones`, con tres textos distintos. La solución y la pista de reintento quedan en campos privados del objeto `Reto`, inmutable y con `slots`. La semilla no se guarda. No serialicen ese objeto: envíen solamente `publica()`.
- La posición de la opción correcta varía según la semilla. Con la misma semilla siempre se obtiene la misma ficha.
- La pista de reintento no incluye la letra, números, la solución, nombres de participantes ni días de la semana.

## Tipos y niveles

| Tipo | Nivel 1 | Nivel 2 | Nivel 3 |
| --- | --- | --- | --- |
| orden | 3 participantes; «antes que» y «después que»; se pregunta por el primer o el último lugar | 4 participantes; se suman pistas de primer o último lugar; se pregunta por cualquier puesto | 5 participantes; se suman «justo antes que» y «no llegó en último lugar» |
| calendario | Desde hoy: mañana o ayer | Desde hoy: pasado mañana o anteayer | Desde ayer, anteayer, mañana o pasado mañana hacia cualquier otra expresión, por ejemplo «Si ayer fue lunes, ¿qué día es pasado mañana?» |
| adivinanza | 5 objetos y animales cotidianos | 5 con una pista engañosa («tengo agujas pero no sé coser») | 5 más abstractas (secreto, silencio, edad) |

**Orden.** Se sortea el orden de llegada y se arma un conjunto de pistas verdaderas. Se agregan pistas hasta que la búsqueda por fuerza bruta en todas las permutaciones deje una sola respuesta y después se quitan las que sobran. `_orden()` rechaza nombres repetidos, pistas contradictorias, empates (más de una respuesta posible) y pistas que revelen directamente el puesto preguntado. Los participantes se listan en orden alfabético para no revelar el orden de llegada.

**Calendario.** Siempre se calcula módulo 7, así que el domingo pasa al lunes y viceversa. Los verbos concuerdan con el tiempo: «fue» para ayer y anteayer, y «es» para las demás expresiones. Los distractores son días cercanos a la respuesta o el día que aparece en la consigna.

**Adivinanzas.** Hay 15 textos originales con dos pistas de hasta 20 palabras cada una, una ayuda para reintentar y cuatro distractores, de los que se sortean dos. La consigna no nombra la solución ni los distractores.

## Pruebas

Desde la raíz:

    python3 -B -m unittest discover -s tests -v
    python3 -B datos_v1/pruebas.py

`tests/test_logica.py` no reutiliza las funciones de resolución del generador. Tiene sus propias tablas de días y ordinales, una clave aparte de adivinanzas y un resolutor por fuerza bruta que interpreta la consigna pública.

- `test_invariantes_900`: 3 tipos × 3 niveles × 100 semillas. Verifica la respuesta única, la ficha sin campos privados, el JSON, la reproducibilidad, la inmutabilidad, tres opciones distintas, la correcta en A, B y C en cada combinación, la corrección y las pistas, y frases de hasta 20 palabras.
- `test_orden_por_nivel`: cantidad de participantes, tipos de pista y puestos preguntados por nivel.
- `test_orden_inverso_y_empates`: el mismo orden expresado con «antes que» y «después que», además de empates, contradicciones, nombres repetidos, pistas que revelan la respuesta y posiciones inválidas.
- `test_calendario_regresiones`: domingo → lunes, «Si ayer fue lunes, ¿qué día es pasado mañana?» → jueves, lunes → domingo hacia atrás y otros casos. También expresiones inválidas.
- `test_calendario_cambio_de_semana`: cada nivel incluye cruces de semana y usa sus propias expresiones.
- `test_banco_de_adivinanzas`: recorre los 15 textos con sus pistas, ayudas, distractores, opciones y corrección.
- `test_cobertura_vs_adivinanzas_distintas`: 100 semillas por nivel producen solo 5 adivinanzas distintas por nivel, 15 en total. La cobertura por semillas no equivale a la variedad de textos.
- `test_invalidos` y `test_ejemplos_publicos`: entradas rechazadas y comprobación de que `ejemplos/logica_publica.json` se puede reproducir con las semillas `('orden', 2, 2)`, `('calendario', 3, 0)` y `('adivinanza', 1, 2)`.

## Pendiente de revisión humana

- Naturalidad y edad adecuada de las 15 adivinanzas, sus ayudas y distractores. Por ejemplo, que «brújula» no se confunda con «reloj» y que «perro» quede bien descartado en «sombra». Las pruebas comprueban la forma, no si el texto es inequívoco para un chico.
- Las fórmulas «llegó después que» frente a «llegó después de», y si «no llegó en último lugar» resulta clara en el nivel 3.
- La dificultad real de cada nivel. Algunas fichas de orden de nivel 3 se resuelven con dos pistas.
- La lectura a distancia en la TV: el largo de las consignas de nivel 3 y el tamaño de letra en la interfaz.
- Ampliar el banco de adivinanzas, porque 5 por nivel se repiten pronto.
