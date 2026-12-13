# Comparación exploratoria de modelos locales

Dos rondas en chats temporales separados por modelo, modo Legacy. Una ejecución por modelo y ronda, con la segunda ronda dentro del mismo chat. Aciertos por igualdad de respuesta ignorando mayúsculas y unidades. Las dos tareas de redacción se evalúan por separado. No se usaron estas respuestas para entrenar. Las descargas aún seguían durante parte de la prueba de Qwen 3B. La caché, el orden, la carga inicial y las colas afectan los tiempos.

| Pregunta abreviada | Clave | Qwen 2.5 3B | Llama 3.2 3B | Qwen 2.5 7B |
|---|---|---|---|---|
| 12 lápices, regala 5, recibe 3 |10|10|12|10|
| 42 menos 17 |25|25|25|25|
| 24 cartas entre 4, pierde 2 cada uno |4|40|4|20|
| 6 + 3 × 4 |18|18|27|18|
| Ana antes que Eva y Eva antes que Noa, segunda |Eva|Noa|Eva|Ana|
| Ayer lunes, pasado mañana |jueves|miércoles|martes|jueves|
| Leo busca su paraguas y Julia se queda leyendo, quién siguió leyendo |Julia|Julia|Julia|Julia|
| El texto menciona nubes negras, ¿dice explícitamente que llovió? |no|no|no|no|
| 16 − 9 + 4 |11|11|11|11|
| 30 fichas entre 5, sumar 2 a cada uno |8|8|32|8|
| Jueves más tres días |domingo|sábado|lunes|domingo|
| Tomás más alto que Ana y más bajo que Pilar, quién es más alta |Pilar|Pilar|Pilar|Pilar|
| Aciertos sobre 12 |12|8|7|10|

| Modelo | Tiempo ronda 1 | Tiempo ronda 2 | Tokens de salida/s por ronda |
|---|---:|---:|---|
| Qwen 2.5 3B |17,82 s|8,81 s|7,46 / 10,49|
| Llama 3.2 3B |16,67 s|18,66 s|11,40 / 10,79|
| Qwen 2.5 7B |39,64 s|57,65 s|5,50 / 5,39|

Tiempos totales reportados por Ollama a través de Open WebUI para toda la tanda, no por pregunta. La carga inicial de Qwen 7B tomó 14,07 s en la primera ronda.

Ronda 1 adicional. Se solicitó una adivinanza sobre el reloj, sin respuesta, con dos pistas y hasta 20 palabras. Qwen 3B dio pistas que no identifican un reloj. Llama superó las 20 palabras. Qwen 7B reveló la respuesta.

Ronda 2 adicional. Se pidió redactar una pregunta con 8 manzanas, comer 3 y comprar 2 sin revelar la solución. Qwen 3B omitió el 8. Llama conservó los números pero cambió el sentido de la acción. Qwen 7B cumplió la consigna.

Conclusión provisional. Usar el 7B para borradores en segundo plano. En la TV, servir ejercicios ya revisados, con las operaciones comprobadas por Python. Doce preguntas no permiten afirmar una precisión general.
