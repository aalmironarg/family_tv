# Family TV 0.7.0 · candidato de laboratorio

La APK consulta la API por HTTPS. El servidor conserva los perfiles y valida los retos. Solo la herramienta editorial opcional habla con Anthropic.

## Preparación

1. Exportar TV_HOST con la IP privada de la VM. Usar bash android/compilar.sh y python3 -B android/verificar.py. El certificado de resultados/red se genera una sola vez y la APK incorpora solo la parte pública. La rotación anual o el cambio de IP exigen recompilar y volver a distribuir la app. Conservar la clave privada únicamente en el entorno privado de despliegue.
2. Usar el mismo directorio resultados/red en la VM y garantizar lectura solo al usuario del servicio (UID 1000). La huella SHA-256 que se muestra en la pantalla de perfiles se compara por un canal de confianza y se guarda en resultados/red/tv.sha256, 64 caracteres hexadecimales en minúscula. La credencial aleatoria permanece en preferencias privadas de Android. Quitar la huella revoca solicitudes nuevas. El piloto admite una sola TV.
3. Tras autorizar la exposición a la LAN, ejecutar docker compose -f compose.tv.yaml up -d --build en el host Docker. Limitar TCP 18762 a la TV en el perímetro de red. PostgreSQL usa un socket Unix y volumen propio. Se inicia con una base vacía, sin copiar los créditos de laboratorio. Sin huella aprobada la API devuelve 401. Para detener usar docker compose -f compose.tv.yaml down conservando el volumen.
4. El usuario debe habilitar voluntariamente Family TV · Tiempo de YouTube en Accesibilidad. El servicio recibe cambios de ventanas y usa el paquete durante la sesión, sin solicitar acceso al contenido de la ventana. El contador incluye menús y pausas. Probar entrada desde el panel, salida anticipada, vencimiento, suspensión, pérdida de red y reinicio en la Xiaomi. Si no llega el cierre, la sesión se computa hasta vencer. Este prototipo no bloquea accesos directos externos ni supervisa Netflix. La pérdida del proceso de Android puede interrumpir el control local.

## Generación editorial opcional

Con el entorno Python del backend, definir ANTHROPIC_MODEL y ANTHROPIC_API_KEY solo para el proceso editorial. Una ejecución de python -m backend.claude_lote lectura 2 --autorizar-consumo solicita tres borradores. También admite acertijo y niveles 1 a 3. Se limita a una petición de texto sintético y 1600 tokens de salida. Consume saldo de API. No iniciar automáticamente. Revisar manualmente exactitud, edad, pistas y duplicados en resultados/pendientes antes de integrar. Ante errores, la TV sigue usando su banco. Nunca enviar audio, datos personales, respuestas ni historial. La API de Claude no concede tiempo.

## Pruebas

Ejecutar python -B -m unittest backend.test_red backend.test_claude_lote backend.test_integracion backend.test_persistencia y python -B -m unittest discover -s tests. El conector de Anthropic se prueba con transporte simulado. Las pruebas no exponen puertos.

## Instalación doméstica 0.7.1

El stack familytv-api de Portainer usa un subdirectorio de servicio en el volumen del proyecto. El archivo privado resultados/portainer-familytv-07.yml conserva el Compose efectivo. No iniciar además el Compose de ejemplo sobre el mismo puerto. El árbol resultados/servicio07 contiene una copia de backend, familytv, ejemplos, dependencias Python 3.11 y resultados. Solo la subcarpeta de datos de PostgreSQL es escribible por el servicio. La base del piloto anterior quedó separada. No copiar una base en uso. Los cambios de Git no cambian automáticamente el servicio. Conservar el volumen del proyecto y el certificado privado durante las actualizaciones.

La pantalla de perfiles admite el extra booleano vinculacion para presentar la huella pública como descripción accesible durante el alta supervisada. El secreto nunca sale de las preferencias excepto como credencial de solicitudes HTTPS. Tras una reinstalación sin conservar datos se necesita una nueva vinculación. El archivo de autorización activo se ubica en resultados/servicio07/resultados/red/tv.sha256. No publicar los archivos de ejecución. Eliminar la autorización del dispositivo extraviado antes de reemplazarlo.

Para usar los retos abrir las tarjetas de Family TV en Projectivy. El temporizador se aplica al acceso de YouTube de Family TV. El botón físico de YouTube, Cast y otras entradas externas quedan fuera de la prueba. La duración incluye menús y pausas. El cupo de 60 minutos se comparte entre perfiles y se reinicia a medianoche de Argentina.
