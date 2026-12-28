# Estado y cola de trabajo

## 0.9.0 · PIN administrado en la VM · pendiente de despliegue

Panel autenticado → Control parental. PIN nuevo de seis cifras, confirmación, duración de 1 a 180 minutos (30 iniciales) y cierre remoto. El PIN anterior de la APK no se migra. Configurar el nuevo desde el panel. Cinco errores bloquean el hogar durante 60 segundos.
La API de TV exige la vinculación existente. El pase adulto solo se conserva en memoria, permite una app por sesión y no modifica créditos infantiles. La TV consulta cada cinco segundos, revoca ante errores y cierra al salir o apagar. El servidor puede mostrar una sesión hasta su vencimiento si se pierde el aviso de cierre. El control requiere Accesibilidad activa.
Actualizar primero la VM con backend.red y migración 004, después la APK firmada con la misma clave. No distribuir credenciales. Ejecutar python -B -m unittest backend.test_adultos backend.test_panel backend.test_red en el entorno de pruebas Linux y las pruebas Kotlin. Verificar cambio de PIN, corte remoto, caída de red, reposo y regresión infantil en la Xiaomi. No dar por desplegado el cambio por tener el código en Git.


## Continuidad Android TV · 0.8.2 instalada en Xiaomi

- Retomar en el worktree codex/android-tv del contenedor familytv-codex. No partir de main ni de claude/ui-design. Antes de editar revisar git status -sb, git diff y git log -3. Solo un agente escribe a la vez. Leer AGENTS.md y CLAUDE.md. No guardar datos familiares, secretos ni claves en Git.
- 0.8.2 compilada y verificada con pruebas Kotlin y SHA256. Tiempo enlazado. Inicio y ciclo Asleep → Awake terminaron en Projectivy. Google TV sigue siendo HOME de sistema. En Favoritos se observó un acceso Netflix Family TV. Sin sesión, los componentes originales de Netflix, Disney+ y YouTube llevaron a sus paneles de Family TV. Pendiente reproducir específicamente el menú duplicado tras consumir cinco minutos con un perfil de prueba.
- 0.8.1 instalada sobre 0.8.0. El servicio Tiempo quedó enlazado. Apertura explícita de las tres actividades originales sin sesión comprobada en Xiaomi, foco en PanelNetflix, PanelDisney y PanelYouTube respectivamente. Música fuera del control. No hay excepción de adultos configurada.
- La sesión se invalida al apagar y se rechazan respuestas tardías de otro ciclo. El servicio usa eventos de ventana sin leer contenido. Si Android desactiva Accesibilidad o todavía no la enlazó, no garantiza bloqueo. No cubre HDMI ni Cast externo.
- set-home-activity informó éxito pero se mantuvo launcherx. 0.8.2 abre Projectivy al conectar el servicio, despertar y detectar HomeActivity de launcherx. Conservar Google TV de respaldo. Accesibilidad se puede desactivar en Ajustes.
- Verificar después de cada actualización el foco tras Inicio, reposo, reinicio y aperturas directas. Falta probar sesión con crédito real, vencimiento durante reproducción, cambio de aplicación, conciliación del saldo tras desconexión y límite diario. La concesión de tiempo sigue en la API. No asumir que las pruebas locales prueban el comportamiento físico.
- Compilar con android/compilar.sh según configuración local y ejecutar android/verificar.py y android/Prueba.kt con Foco.kt y Reglas.kt. No publicar artefactos privados.


## Hito 1 completado · Motor matemático comprobable

Se integraron familytv/motor.py, familytv/demo.py, tests/test_motor.py, README.md y ejemplos/retos_publicos.json. La validación local pasó con tres grupos de pruebas, incluidos 900 casos generados (3 tipos × 3 niveles × 100 semillas), tres regresiones específicas y entradas inválidas. Los controles de los 600 registros sintéticos también pasaron. La demostración solo publica tipo, nivel, consigna y opciones. No administra saldos ni se desplegó en el televisor.

### Criterios originales verificados
Construir una biblioteca Python 3.11+ de dominio con biblioteca estándar, sin red, en familytv/. Incluir pruebas en tests/, ejemplo de consola y README. No hace falta interfaz, base de datos ni permisos de administrador.

1. Generar cambios de cantidad, series de incremento constante y repartos exactos con un cambio por persona. Parametrizar nivel, tipo y semilla. Evitar negativos, divisiones inexactas, ambigüedades y distractores repetidos. Cuidar singular y plural. Incluir tres opciones en posiciones variables y una única correcta.
2. Separar ficha pública para TV y solución privada. Devolver veredicto y pista de reintento sin solución ante un error. Rechazar valores inválidos y opciones ajenas. No otorgar saldo aún.
3. Verificar los ejemplos problemáticos de la comparación: 12 − 5 + 3 = 10, 24 ÷ 4 − 2 = 4, 30 ÷ 5 + 2 = 8. Agregar invariantes en al menos 100 semillas por tipo y pruebas para evitar que se filtren soluciones. Comprobar resultados de forma independiente de la función generadora.
4. Producir una muestra de tres retos públicos y documentación para ejecutar los tests. Actualizar este estado y detenerse con un resumen y los resultados, incluso si algún bloqueo impide completar parte del trabajo.

## Hito 2 completado en la rama claude/education · Lógica y acertijos

Se agregaron familytv/logica.py, tests/test_logica.py, ejemplos/logica_publica.json y docs/LOGICA.md. No se modificaron el motor matemático, la demo ni los datos previos. La API es la misma que la del motor: generar(tipo, nivel, semilla) con los tipos orden, calendario y adivinanza; publica() devuelve tipo, nivel, consigna y tres opciones de texto, y corregir(letra) devuelve correcta y pista. Ver [documentación](docs/LOGICA.md).

- Orden: de 3 a 5 participantes según el nivel. Las pistas son «antes que», «después que», «justo antes que», primer o último lugar y «no llegó en último lugar». Una búsqueda por fuerza bruta garantiza una única respuesta. Se rechazan empates, contradicciones y pistas que revelan la respuesta.
- Calendario: hoy, ayer, anteayer, mañana y pasado mañana, con cambio de semana. Se cubre el caso «Si ayer fue lunes, ¿qué día es pasado mañana?», cuya respuesta es jueves.
- Adivinanzas: 15 textos originales (5 por nivel) con dos pistas cada uno, ayuda para reintentar sin nombrar la solución y cuatro distractores.
- Validación local del 13/12/2026: `python3 -B -m unittest discover -s tests -v` corrió 12 pruebas y todas pasaron. Incluye las 900 combinaciones del hito 2 (3 tipos × 3 niveles × 100 semillas) y las 3 pruebas del motor matemático. `python3 -B datos_v1/pruebas.py` terminó en OK con 600 registros. La integración posterior verificó la salida de la demostración matemática.
- Pendiente de revisión humana: la naturalidad y lo inequívoco de las adivinanzas y sus distractores, las fórmulas «después que» y «no llegó en último lugar», la dificultad real por nivel y la lectura a distancia. Los detalles están en docs/LOGICA.md.

## Integración de laboratorio

El prototipo conecta los seis tipos de reto con la [API](backend/README.md) y una base PostgreSQL temporal. Las 12 pruebas educativas y las 8 de integración pasaron. La demo matemática coincide con sus ejemplos. Los controles de 600 registros pasaron. La demo interactiva permite responder y simular el consumo de YouTube sin abrir puertos.

Los valores provisionales son cinco minutos por acierto, hasta una hora compartida por día y corte a medianoche local. El valor devuelto en un reenvío es el crédito histórico del reto, nunca una segunda acreditación.

La integración de laboratorio no aplica un bloqueo efectivo de YouTube ni despliega servicios permanentes. Sigue pendiente la ejecución directa de Codex CLI dentro de Docker sin relajar las protecciones.

## Hito 3 · APK de práctica 0.3.0

La rama codex/android-tv incorpora el [piloto independiente](android/README.md), con 195 desafíos y seis lecturas. Se verificaron compilación, firma V3, contenido y navegación lógica de 37 posiciones. Las 12 pruebas de los motores y los 600 registros pasaron. No se instaló ni se abrió la APK en un dispositivo. El PIN cubre únicamente los ajustes del piloto. La galería es interna. El audio mide nivel, sin transcripción. Quedan pendientes probar la TV, evaluar la legibilidad a distancia, autenticar y conectar el backend y verificar el control parental real.


## Hito 4 · Reglas de tiempo en el piloto 0.4.0

La 0.3.0 se instaló y abrió en la Xiaomi como aplicación independiente. La 0.4.0 agrega un editor protegido por el PIN existente con cinco límites, cinco premios, modo de acumulación, aviso, acción de fin y simulación interactiva. Los cambios se guardan localmente con confirmación explícita y se puede cancelar. Se impide iniciar una app con tope cero desde el piloto. YouTube mantiene su simulación y un máximo compartido de 60 minutos.

Se verificaron la compilación Android, la firma V3, las 201 fichas y los recorridos en JVM del editor, los 38 focos previos y de Adultos, el PIN sintético, los rangos y la persistencia por serialización. Pasaron las 12 pruebas educativas y los controles de los 600 registros. Falta validar visualmente el panel con el control, conectar la política al saldo de la VM con autenticación y poder medir y detener sesiones de otras apps. El simulador no acredita tiempo ni interrumpe reproducciones.

## Panel de Projectivy · 0.5.0

Se actualizó el piloto de la Xiaomi. La entrada PanelNetflix mostró el selector de retos para Netflix. Hay siete categorías por servicio, incluida lectura y comprensión. Se comprobaron 39 posiciones, las reglas y los siete destinos en JVM, además de las pruebas educativas. Projectivy agrupó los alias. Se compilaron y verificaron siete accesos auxiliares para probarlos como tarjetas independientes. Falta validar el recorrido completo en cada servicio. Google TV sigue disponible. Continúan simulados los saldos y YouTube. Las propuestas para Claude están en docs/PROPUESTA_CLAUDE.md.

## 0.6.0 · Piloto preparado en la rama Android

Projectivy → perfil (Luna, Sol o Estrella) → reto o lectura → validación de la API → saldo individual. Sin conexión hay práctica sin créditos ni apertura de apps. El piloto mantiene YouTube en simulación y el PIN sin configurar. La API limita el total diario a 3600 segundos por hogar. Se verificaron 10 pruebas de backend con PostgreSQL, incluido reinicio y concurrencia, 12 del motor, 600 registros educativos, navegación de 42 posiciones y firma V3 de resultados/FamilyTV-0.6.0.apk. No se inició el servicio permanente ni se instaló la APK en la Xiaomi. Próximo paso: prueba supervisada con el puente temporal descrito en backend/README.md. Quedan por verificar el recorrido físico, el descuento durante reproducción y el micrófono.

## 0.6.0 · Ensayo en Xiaomi completado

APK actualizada sobre 0.5.0. Se invocaron directamente PanelRetos y PanelLecturas mediante ADB, con API de prueba en la VM y PostgreSQL persistente. En nivel 1, un error dejó el saldo en cero y un acierto en el mismo ejercicio acreditó 300 s. Nivel 2 empezó en cero y ganó 300 s en comprensión lectora. Se verificaron ambos registros independientes y la pantalla de éxito. Se usaron respuestas sintéticas automatizadas. El cupo conjunto de prueba incluye esos 600 s hasta el cambio de día. Se retiró el puente, se cerró la API y se volvió a Netflix. Sigue pendiente la conexión permanente autenticada, el recorrido desde las tarjetas visibles de Projectivy, la voz y el control de reproducción.

## Candidato 0.7.0

Se compiló y verificó la APK con 213 actividades, 18 lecturas en total y 12 nuevas redactadas por Claude Code y revisadas. Se prepararon conexión HTTPS con huella de dispositivo, Compose y temporizador experimental para sesiones de YouTube iniciadas desde Family TV. Se probaron 12 casos del backend incluido el generador editorial simulado, 12 del motor y 600 registros. No se activó la API de pago de Claude. Pendientes de autorización y verificación el despliegue LAN, la vinculación y la prueba física del servicio de accesibilidad. La TV conserva la versión 0.6.0. Ver docs/PILOTO_07.md.

## 0.7.1 · Servicio instalado

Se instaló la actualización firmada en la Xiaomi, se desplegó familytv-api con reinicio automático en Portainer y se registró la huella de la TV. API sin credencial respondió 401, healthcheck healthy. Se conservaron dos perfiles con 300 segundos cada uno y se verificó desde la TV el saldo de Luna por HTTPS sin adb reverse. La ubicación de los datos de esta instalación se describe en docs/PILOTO_07.md. Falta confirmar el servicio de tiempo y comprobar el retorno en la TV. PIN pendiente.

## 0.7.2 · Control de Netflix desde Family TV
En 0.7.1 Netflix se abría después del acierto sin iniciar sesión. Ahora Netflix y YouTube solicitan el saldo acumulado del perfil por la misma ruta de sesión (/youtube). El tope de créditos sigue siendo familiar. La cuenta comienza al autorizar y abarca menús y pausas. Sin servicio de Accesibilidad o sin autorización se impide la apertura desde Family TV.

Prueba pendiente en Xiaomi con Family TV · Tiempo de video activo. Verificar con saldo inicial cero que un acierto permita 300 s, vuelva a PanelNetflix y deje saldo cero. Probar salida anticipada y reingreso. El botón físico, las apps originales y otros accesos externos siguen fuera de control. No se modificaron el PIN ni el servidor.

## 0.8.0 · Candidata de desarrollo, sin desplegar
Conservar los tres UUID por posición. Niveles 7 años, sexto grado y tercero de secundaria. Los alias de prueba evitan incluir nombres personales. Hay 22 fichas originales de Reading y Writing de opción múltiple por HTTPS. Secundaria inicia la grilla en Reading. No evalúa escritura libre.

El administrador puede colocar el archivo premios.json exportado por el panel local en resultados/red antes de iniciar el servicio. El servidor lee minutos enteros entre 0 y 60 y fija el premio al emitir el reto. No hay ruta infantil para editarlo. Clásicos y especiales se reservan para futuras categorías. La API red.py activa la política por perfil y la migración 002, que cuenta sesiones previas sin aplicación como YouTube. Publicar API y cliente coordinadamente, el cliente anterior no distingue Netflix. Respaldar datos antes de migrar. El modo de pruebas anterior se mantiene al omitir premios en crear_app.

Se probaron PostgreSQL temporal, 12 casos, navegación de 44 posiciones y firma de APK. Faltan integración de producción y prueba física del temporizador, accesos externos y arranque. Sin cambios de PIN, HOME ni permisos.

## Panel web de administración · VM 101
Stack familytv-api actualizado con resultados/portainer-familytv-08.yml. Código de ejecución en resultados/servicio08. Se reutiliza el volumen de datos de servicio07 y se conserva pre-panel.dump dentro de pg-piloto. No abrir dos procesos PostgreSQL sobre el mismo volumen. La copia antigua de la API no conoce los nuevos límites. Para una reversión completa probar restauración sobre una base independiente antes de cambiar el servicio.

Panel HTTPS en 18763. Clave privada en resultados/clave-panel.txt del contenedor de desarrollo, sólo su huella en el servicio. TV en 18762 con autorización separada. El panel usa los alias por nivel, muestra el consumo del día cada 15 segundos y permite editar recompensas y franjas de hora entera. Se aplica al emitir retos e iniciar sesiones. La APK anterior envía las sesiones sin identificador de aplicación como YouTube. Pendiente instalación de 0.8.0 y prueba de Accesibilidad. Validados 15 tests en entorno temporal, respuestas HTTPS 401 sin credencial y 200 con acceso de administración y tres perfiles. No se editaron los premios de producción durante la validación.
