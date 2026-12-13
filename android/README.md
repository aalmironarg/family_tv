# Family TV para Android · piloto 0.4.0

El paquete ar.familytv.piloto es una aplicación Leanback independiente con una actividad Kotlin y una vista Canvas. El lienzo lógico de 960 × 540 se adapta a la salida horizontal. Está dirigido a API 34, con mínimo 28. No registra la categoría HOME ni requiere pantalla táctil. La compilación no instala nada en la TV.

## Qué probar con el control

1. El foco inicial queda en Spotify. Las flechas permiten seleccionar las cinco aplicaciones, Retos, Lecturas, Galería y Adultos. OK confirma. Atrás vuelve y desde el inicio cierra Family TV.
2. Un reto correcto habilita un botón para abrir la aplicación elegida si está disponible. YouTube queda en modo de simulación. No se controla el uso fuera de esta app. La versión piloto no reemplaza controles parentales del sistema.
3. Los ejercicios se generan en la compilación desde los dos motores. Las lecturas son adaptaciones libres de Esopo. Hay una pregunta de comprensión después de cada una. No se valida pronunciación. La corrección local es inspeccionable en el paquete y sirve solo para practicar. No acredita saldo real ni debe aceptarse como prueba por el servidor.
4. La primera persona que entra en Adultos configura un PIN local de seis cifras. Hacelo antes de compartir el equipo. Ese PIN protege el nivel, las reglas y la prueba de audio. Se aplica una pausa de un minuto tras cinco fallos consecutivos. No protege otras apps, los ajustes de Android o el borrado de datos. No existe PIN predeterminado.
5. La prueba solicita el permiso de audio al iniciarla. Una vez concedido, OK mide el pico de señal durante tres segundos y descarta las muestras. Sin señal se puede seguir leyendo. El APK no solicita Internet.
6. Galería presenta tres ilustraciones originales. Tras tres minutos de inactividad en la página principal se activa dentro de la app. El protector del sistema permanece intacto.

## Configurar reglas desde la TV

Desde la fila de aplicaciones subí a Adultos, ingresá o creá tu PIN y bajá a Reglas de tiempo. El borrador se comparte entre las personas que usan este perfil de Android. Se guarda únicamente en la TV y no modifica la VM.

- Subí o bajá para elegir sección. OK entra a las filas. Con izquierda y derecha ajustá el valor. OK o Atrás vuelve al menú de secciones.
- Aplicaciones permite configurar el tiempo diario en pasos de 5 min. YouTube tiene un techo compartido de 60 min. Para las otras apps podés elegir hasta 240 min o Sin límite, a la derecha de 240. En 0 queda bloqueada la apertura desde este piloto. Los botones externos y Google TV conservan su comportamiento.
- Premios asigna de 1 a 60 min por acierto. Sumas y restas cuentan como cálculo. Las series y los repartos cuentan como problemas. Orden, calendario y adivinanzas cuentan como lógica. Las fábulas usan comprensión. La lectura oral se puede simular mientras se desarrolla la verificación de voz.
- Sesión permite elegir un reto por vez o acumular aciertos, el aviso en segundos y el regreso al inicio o al reto. Sin límite conserva el reto inicial. En la simulación el tope diario prevalece sobre los premios y no se muestra un aviso que iguale o supere la sesión.
- Simular permite indicar la app, la actividad, la cantidad de aciertos del mismo tipo y los minutos usados hoy. Probá YouTube con 55 min usados y un problema de 10 min. Quedan 5 min, incluso si se acumularon más premios. Estos datos de ejemplo no se guardan.
- Elegí Guardar cambios y pulsá OK. Atrás desde las secciones permite descartar o continuar editando. Si salís al sistema se cierra el área protegida y se pierde el borrador por privacidad.

Los tiempos, los avisos y la interrupción son una simulación. El único bloqueo activo en este menú es el valor 0 dentro de Family TV. Los minutos de práctica no acreditan saldo del servidor. YouTube sigue sin abrirse en esta versión. El modo inicial es un reto por vez. Los límites propuestos son 120 min para Netflix y Disney+, 60 para YouTube y sin tope para las dos apps musicales.

## Compilar en Linux x86-64

Desde la raíz con Bash, curl, unzip, tar y Python 3.11. El primer paso descarga Temurin JDK 17, Kotlin 2.0.21 y herramientas Android y las extrae en build. El segundo genera una clave de prueba local en la primera compilación y la reutiliza en las siguientes. Conservar el directorio de firma privado si se desea actualizar la instalación de prueba.

    bash android/herramientas.sh
    bash android/compilar.sh
    python3 -B android/verificar.py
    JAVA_HOME="$PWD/build/jdk" build/kotlinc/bin/kotlinc android/src/Foco.kt android/src/Reglas.kt android/Prueba.kt -include-runtime -d build/prueba.jar
    build/jdk/bin/java -jar build/prueba.jar

El resultado es build/FamilyTV.apk. No subir las claves ni los archivos de build. Las pruebas de JVM comprueban el grafo de foco y la derivación del PIN. Quedan por comprobar la instalación, el comportamiento del fabricante, el audio y la legibilidad física. El saldo de PostgreSQL y la integración de voz del servidor quedan fuera de este piloto sin red.

## Projectivy y Family TV 0.5.0

Las tarjetas de Family TV se identifican por su prefijo. Las cinco de entretenimiento entran al selector de desafíos para la app indicada. La sexta abre Retos y la séptima Lecturas. El destino se limita a la lista interna, nunca a un nombre de paquete elegido por otra app. Los accesos de práctica no abren servicios. La tarjeta de YouTube sigue en modo de simulación. Los aciertos anteriores no autorizan nuevas entradas.

Desde las categorías, bajá a Lectura y comprensión si preferís una fábula para avanzar. Leé, presioná OK y respondé la pregunta. El piloto comprueba la respuesta, sin usar el micrófono. Los límites positivos siguen simulados. En una instalación nueva, agregá a Projectivy únicamente los accesos educativos. Ocultá las filas directas y Continuar viendo. Esto organiza la navegación pero no bloquea el botón de Netflix, Google TV ni otros accesos externos.

Las imágenes del panel se pueden regenerar desde la raíz con build/jdk/bin/java -Djava.awt.headless=true android/Tarjetas.java y las fuentes DejaVu Sans instaladas.

En Projectivy 4.74 c101 las entradas de una misma aplicación se agrupan. Después de compilar la app principal, ejecutar bash android/accesos.sh. El script usa la firma local y genera siete APK auxiliares en resultados/panel, con prefijos 01 a 07 y sin permisos. Cada acceso inicia una actividad explícita de Family TV. Los accesos requieren la versión 0.5.0 o posterior. Para volver atrás se pueden quitar individualmente sin borrar los datos del piloto.
