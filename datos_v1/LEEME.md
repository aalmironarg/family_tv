# Family TV • Datos educativos en español argentino • v1
Este paquete es un piloto de ajuste supervisado de texto y evaluación. Los ejemplos son sintéticos, con nombres ficticios y lecturas originales. No se recopilaron audios, historiales ni datos de menores. No incluye grabaciones, pesos entrenados ni un servicio con acceso a Proxmox.

## Qué revisar primero

Abrí datos/revision.csv con separador de punto y coma, en UTF-8. La columna de referencia es para el adulto y no debe mostrarse al chico. Las 600 filas quedan pendientes de revisión pedagógica. Las edades son orientativas. La planilla es una copia para revisión, editarla no modifica los JSONL. Incorporá correcciones al generador antes de regenerar.

| Archivos en datos/ | Uso | Filas |
|---|---|---:|
| train.jsonl | Ejemplos para ajuste supervisado | 480 |
| validation.jsonl | Desarrollo y selección del modelo | 60 |
| test.jsonl | Prueba final reservada | 60 |

Cada línea JSON usa messages con roles user y assistant. Los archivos con sufijo _fichas añaden id, grupo, edad, tarea, consigna, respuesta, referencia, datos y texto. Son vistas de los mismos 600 ejemplos. No concatenar ambas vistas. No pasar la referencia ni la respuesta al modelo durante la evaluación.

- 60 ejemplos por categoría de cambios en cantidades, redacción de problemas, reparto, prioridad de operaciones, pistas, calendario, orden y series.
- 20 lecturas con tres preguntas cada una. Se practica distinguir hechos explícitos de información ausente. «No» significa que el texto no lo dice.
- 30 adivinanzas con dos tareas cada una, redactar y resolver. Aceptar sinónimos válidos al revisar.
- Particiones fijas por grupo. Ninguna historia ni pareja de adivinanza pasa de una partición a otra. Pueden repetirse vocabulario, plantillas y operaciones equivalentes. Los números de la misma combinación se mantienen juntos dentro de cada tarea. La prueba de 12 preguntas incluida en comparación es independiente de estos datos.
- El conjunto es pequeño y usa plantillas. Una evaluación adicional con textos inéditos de personas adultas es necesaria para estimar generalización. Revisar especialmente pistas, naturalidad y respuestas alternativas antes de entrenar.
- Para adivinanzas verificar dos pistas, hasta 20 palabras, lenguaje natural y solución oculta. Para redacción exigir datos y operaciones en orden, una pregunta clara y sin solución. Para pistas exigir utilidad, respeto y ausencia de la respuesta. Para comprensión verificar el sentido, admitiendo paráfrasis.

## Reproducir y comprobar

Con Python 3.11 y sin dependencias externas, ejecutar en una copia extraída del paquete.

    python3 -B pruebas.py

Prueba sin conexión con respuestas de referencia simuladas para verificar la reanudación. Para crear nuevamente los datos, ejecutar python3 generar.py en una copia vacía de trabajo. Esto reemplaza los JSONL y el CSV de revisión. La semilla es 101.

## Evaluación opcional con Docker Compose

Ejecutar desde el directorio datos_v1 con una cuenta que tenga acceso a Docker. Requiere Docker Compose, la red familytv_ia existente, el servicio ollama y el modelo instalado. La primera ejecución descarga la imagen oficial de Python. El contenedor consulta a Ollama directamente dentro de Docker, sin usar la interfaz web, publicar puertos ni montar el socket Docker. No necesita el túnel SSH después de arrancar.

Si el servicio ollama ya utiliza una red con otro nombre, agregá OLLAMA_NETWORK con ese valor al archivo .env después del paso de creación y usá ese mismo nombre al inspeccionar la red. Confirmá que el servicio responda al nombre ollama en esa red.

    mkdir -p resultados
    printf 'LOCAL_UID=%s\nLOCAL_GID=%s\n' "$(id -u)" "$(id -g)" > .env
    sudo docker network inspect familytv_ia --format '{{.Name}}'
    sudo docker compose config --quiet
    sudo env MODELO=qwen2.5:3b LIMITE=3 docker compose up -d
    sudo docker compose logs -f evaluador

Ctrl+C sale de los logs. Para comprobar si terminó, ejecutar sudo docker compose ps -a. Una salida 0 indica que completó el lote, independientemente de los aciertos. Después de terminar la muestra, iniciar el lote completo.

    sudo env MODELO=qwen2.5:3b LIMITE=60 docker compose up -d

Se puede cambiar MODELO a llama3.2:3b o qwen2.5:7b, siempre después de terminar el trabajo anterior. El evaluador consulta un modelo a la vez. Cada petición solo contiene la consigna. Por defecto usa validation. Reservar PARTICION=test para una única evaluación final. Las peticiones usan temperatura 0 y contexto 2048. Los tiempos no son comparables directamente con los de Open WebUI.

Los JSON individuales y resumen.json quedan en resultados por modelo, partición y huella de los datos. Los trabajos son finitos y se detienen tras tres errores consecutivos. Para reanudar ejecutar el mismo comando. Al cambiar pesos utilizar una etiqueta nueva y agregarla a MODELS en evaluar.py para evitar reutilizar resultados. Para detener un lote ejecutar sudo docker compose stop evaluador. Si el servidor se apaga hay que relanzar el lote. No hay programación periódica instalada.

La evaluación automática compara respuestas cerradas normalizando mayúsculas, tildes y puntuación final. Una diferencia indica que conviene revisar la respuesta. Las respuestas libres se reservan para revisión humana. El resumen contabiliza pendientes, coincidencias y casos que exigen revisión. No asigna premios ni decide el acceso de los chicos. Validar siempre operaciones y saldo de minutos en el backend.

## Antes de ajustar un modelo

Primero evaluar la base, revisar y diversificar los ejemplos de entrenamiento y acordar criterios de aceptación. Usar solo train para actualizar pesos. Elegir configuración con validation y medir el resultado final en test. Revisar la licencia del modelo elegido antes de distribuir adaptaciones. El paquete no ejecuta entrenamiento ni configura credenciales.
