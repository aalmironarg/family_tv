# Family TV para Android · piloto 0.3.0

El paquete ar.familytv.piloto es una aplicación Leanback independiente con una actividad Kotlin y una vista Canvas. El lienzo lógico de 960 × 540 se adapta a la salida horizontal. Está dirigido a API 34, con mínimo 28. No registra la categoría HOME ni requiere pantalla táctil. La compilación no instala nada en la TV.

## Qué probar con el control

1. El foco inicial queda en Spotify. Las flechas permiten seleccionar las cinco aplicaciones, Retos, Lecturas, Galería y Adultos. OK confirma. Atrás vuelve y desde el inicio cierra Family TV.
2. Un reto correcto habilita un botón para abrir la aplicación elegida si está disponible. YouTube queda en modo de simulación. No se controla el uso fuera de esta app. La versión piloto no reemplaza controles parentales del sistema.
3. Los ejercicios se generan en la compilación desde los dos motores. Las lecturas son adaptaciones libres de Esopo. Hay una pregunta de comprensión después de cada una. No se valida pronunciación. La corrección local es inspeccionable en el paquete y sirve solo para practicar. No acredita saldo real ni debe aceptarse como prueba por el servidor.
4. La primera persona que entra en Adultos configura un PIN local de seis cifras. Hacelo antes de compartir el equipo. Ese PIN protege el nivel y la prueba de audio. Se aplica una pausa de un minuto tras cinco fallos consecutivos. No protege otras apps, los ajustes de Android o el borrado de datos. No existe PIN predeterminado.
5. La prueba solicita el permiso de audio al iniciarla. Una vez concedido, OK mide el pico de señal durante tres segundos y descarta las muestras. Sin señal se puede seguir leyendo. El APK no solicita Internet.
6. Galería presenta tres ilustraciones originales. Tras tres minutos de inactividad en la página principal se activa dentro de la app. El protector del sistema permanece intacto.

## Compilar en Linux x86-64

Desde la raíz con Bash, curl, unzip, tar y Python 3.11. El primer paso descarga Temurin JDK 17, Kotlin 2.0.21 y herramientas Android y las extrae en build. El segundo genera una clave de prueba local en la primera compilación y la reutiliza en las siguientes. Conservar el directorio de firma privado si se desea actualizar la instalación de prueba.

    bash android/herramientas.sh
    bash android/compilar.sh
    python3 -B android/verificar.py
    JAVA_HOME="$PWD/build/jdk" build/kotlinc/bin/kotlinc android/src/Foco.kt android/Prueba.kt -include-runtime -d build/prueba.jar
    build/jdk/bin/java -jar build/prueba.jar

El resultado es build/FamilyTV.apk. No subir las claves ni los archivos de build. Las pruebas de JVM comprueban el grafo de foco y la derivación del PIN. Quedan por comprobar la instalación, el comportamiento del fabricante, el audio y la legibilidad física. El saldo de PostgreSQL y la integración de voz del servidor quedan fuera de este piloto sin red.
