# Family TV · Contexto técnico y de producto

## Experiencia familiar

El proyecto usa una Xiaomi MiTV-MOEU0 con Google TV (Android 14, API 34). Interfaz 1920×1080 sobre panel 4K, densidad 320 dpi, ABI armeabi-v7a de 32 bits, RAM visible 2,32 GiB. Diseñar cliente liviano Kotlin y Compose for TV, controlado con flechas, OK y Atrás, siempre con foco visible, contraste alto y letras grandes. Instalar como app independiente durante el desarrollo. El launcher actual es com.google.android.apps.tv.launcherx. No hay prueba de reemplazo persistente ni control total de accesos externos.

Pantalla con perfiles infantiles por nivel orientativo y perfil adulto protegido por PIN. Diseño limpio. En la fila principal, conservar este orden:
1. Netflix (com.netflix.ninja)
2. Disney+ (com.disney.disneyplus)
3. Spotify (com.spotify.tv.android), protagonista central con tarjeta más grande
4. YouTube (com.google.android.youtube.tv)
5. YouTube Music (com.google.android.youtube.tvmusic)

No mostrar HBO Max, Prime Video, Globoplay, Paramount+, Claro TV+ ni Roblox. No se confirmó su desinstalación. No actuar sobre ellos ni sobre otros juegos. El perfil de la app no equivale a un usuario Android.

## Aprendizaje y tiempo

- Matemática gradual, acertijos, lógica, lectura oral de historias originales o clásicos de dominio público con traducciones habilitadas, preguntas de comprensión. Adaptar dificultad sin datos personales en el código. Devolver pistas cálidas, nunca castigar errores del reconocimiento de voz.
- Regla explícita de origen: filtro de contenido u horario en YouTube y como máximo 60 minutos acumulados por día. Queda pendiente confirmar si el límite es conjunto familiar, por perfil, solo YouTube o todo entretenimiento. Parametrizar alcance. Para prototipo usar límite familiar compartido de YouTube como opción conservadora, no multiplicable por cambio de perfil. Lectura, ejercicios y modo museo no consumen saldo. Minutos por desafío configurables, no asumir valores definitivos.
- Zona horaria de prueba: America/Argentina/Cordoba. A futuro manejar corte a medianoche, persistencia ante reinicios, múltiples dispositivos, sesiones concurrentes, desconexión, acciones idempotentes y autorización parental. Un botón físico, Cast, Assistant o HOME podría evadir el launcher. No afirmar que existe bloqueo efectivo hasta probarlo en la TV. No alterar salvaguardas de Google TV.
- La TV declara reconocimiento de voz pero no android.hardware.microphone. Comprobar con APK y consentimiento si el micrófono del control es accesible. Alternativas USB o celular. Procesar con Faster-Whisper local en memoria, descartar audio y no almacenarlo por defecto. Ofrecer alternativa manual o pregunta si falla el micrófono.
- Modo museo: en inactividad mostrar arte autorizado con título, autor, año y contexto breve. Evaluar DreamService, Google Backdrop es el actual. El temporizador de apagado observado no garantiza el tiempo real del protector.

## Infraestructura

El motor actual funciona localmente con Python. El entorno de referencia utiliza Docker en una VM Linux sobre Proxmox. El evaluador opcional se conecta a Ollama por la red interna de Docker. Mantener las interfaces administrativas privadas. Para el diseño futuro y el flujo de datos, consultar [Arquitectura](docs/ARQUITECTURA.md).

En una [muestra preliminar](datos_v1/comparacion.md) se compararon Qwen 2.5 3B, Llama 3.2 3B y Qwen 2.5 7B. Doce preguntas no permiten inferir una precisión general. El sistema debe funcionar sin depender de inferencia en vivo.

El conjunto piloto incluye 600 ejemplos sintéticos con plantillas repetidas. Hay 480 de entrenamiento, 60 de validación y 60 de prueba. Requieren revisión pedagógica. Las claves y referencias se usan para evaluación y nunca se incluyen en la vista infantil.
