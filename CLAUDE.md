# Family TV · Continuidad en Claude Code

Trabajá en español rioplatense. Antes de editar, leé AGENTS.md, CONTEXTO.md, ESTADO.md, README.md y datos_v1/LEEME.md en este repositorio. Revisá git status y respetá cambios locales. Si el entorno no tiene Git, abrí los archivos incluidos y no supongas que tenés acceso a la VM.

## Lo que ya está verificado

- La biblioteca Python 3.11 funciona sin red. familytv/motor.py ofrece generar(tipo, nivel, semilla), publica() y corregir(letra). No serialices el objeto privado. La ficha infantil contiene tipo, nivel, consigna y opciones. La respuesta viaja separada del lado del servidor.
- Tipos existentes: cambios, serie, reparto. Tres niveles, tres opciones, pistas sin solución. tests/test_motor.py comprueba 900 combinaciones, regresiones y entradas inválidas. ejemplos/retos_publicos.json es una muestra reproducible.
- Los 600 ejemplos sintéticos están separados en 480/60/60 y requieren revisión pedagógica. No usar la partición test para desarrollo ni entrenar modelos por iniciativa propia. El motor funciona sin Ollama.
- Respetá el aislamiento del entorno. No accedas a credenciales, al resto del HomeLab ni a la TV.

## Próxima tarea propuesta si el titular pide continuar con el hito 2

Desarrollá el motor de lógica y acertijos, compatible con la API pública del motor matemático. Conservá el comportamiento existente y no agregues dependencias. Avanzá únicamente con este hito. Si ESTADO.md indica que ya terminó, no lo repitas.

1. Agregá familytv/logica.py con orden de llegada, calendario y adivinanzas. Usá semillas reproducibles y niveles 1 a 3. Para ordenar, construí relaciones que garanticen una única respuesta. Para fechas, cubrí cambios de semana y expresiones como ayer y pasado mañana. Para adivinanzas, prepará al menos 12 textos originales revisables, con dos pistas y distractores inequívocos.
2. Devolvé tres opciones A, B y C diferentes, con una correcta en posición variable. Validá entradas y rechazá opciones inválidas. La pista de reintento no debe indicar la letra ni nombrar la solución. No expongas campos de corrección, semillas ni metadatos privados en la ficha del chico. Usá textos legibles a distancia.
3. Sumá pruebas en tests/test_logica.py para cada tipo y nivel con 100 semillas por combinación. Incluí orden inverso y empates inválidos, cambio de domingo a lunes y el caso «si ayer fue lunes, pasado mañana es jueves». Separá cobertura por semillas del número de adivinanzas realmente distintas. Verificá las opciones y las pistas de todos los textos.
4. Generá tres ejemplos públicos nuevos en ejemplos/logica_publica.json. Mantené intactos los datos previos. Documentá el uso, las pruebas y lo que necesita revisión humana. Actualizá ESTADO.md y detenete con un resumen preciso de cambios y pruebas ejecutadas.

## Cómo validar desde la raíz

    python3 -B -m unittest discover -s tests -v
    python3 -B datos_v1/pruebas.py
    python3 -B -m familytv.demo

En Windows se puede usar python en lugar de python3. Si no podés ejecutar una prueba, informalo. Sin despliegue, acceso remoto, instalación de paquetes, cambios del host, cuentas nuevas ni publicación de archivos. No inicies simultáneamente dos agentes con escritura sobre los mismos archivos.

## Decisiones para etapas posteriores

Acordar el alcance del máximo diario de 60 minutos y la política por perfil antes de implementar saldos. Confirmar el acceso real al micrófono mediante APK. Quedan pendientes la API, la biblioteca de lecturas, la app TV, el modo museo y el control parental efectivo. El servicio educativo deberá funcionar sin un modelo de lenguaje activo.
