# Tablero de desarrollo

[Arquitectura](ARQUITECTURA.md) · [Estado de las entregas](../ESTADO.md)

**Objetivo de la primera demostración** · Elegir un perfil, resolver un reto, recibir minutos dentro de la política familiar y abrir una aplicación permitida. La prueba de control efectivo en el dispositivo es una entrega independiente.

## Avance en la rama de integración

- C02, CL02, CL03 y CL04 cuentan con una primera entrega. El detalle de las pruebas está en [Estado](../ESTADO.md). CL10 tiene pistas para los seis tipos de reto. Las adivinanzas y la progresión requieren revisión humana.
- C03 a C08 y C18 tienen un prototipo local con PostgreSQL y sesiones simuladas. Siguen pendientes la autenticación, la validación de políticas familiares, el seguimiento real de la reproducción y las pruebas en el dispositivo.
- C01 sigue pendiente por las restricciones de creación de espacios de nombres dentro de Docker. No se modificaron las protecciones.

## Codex · Plataforma e integración

| ID | Tarea | Entrega verificable |
| --- | --- | --- |
| C01 | Aislamiento del entorno | Ejecutar pruebas desde el agente sin desactivar protecciones. |
| C02 | Espacios de desarrollo | Separar ramas, directorios y responsables. |
| C03 | PostgreSQL | Esquema y migraciones para perfiles, sesiones y movimientos. |
| C04 | FastAPI | Contratos de retos, respuestas y saldo con pruebas de privacidad. |
| C05 | Perfiles | Separar niveles de aprendizaje y perfil adulto. |
| C06 | Recompensas | Acreditar cada reto una sola vez. |
| C07 | Límites diarios | Verificar horarios, tope acumulado y cambio de día. |
| C08 | Persistencia | Recuperar sesiones y estadísticas después de un reinicio. |
| C09 | PIN parental | Proteger la configuración y las excepciones. |
| C10 | Android TV | Prototipo Kotlin navegable con el control remoto. |
| C11 | Aplicaciones | Abrir apps permitidas y manejar ausencias. |
| C12 | YouTube | Probar el límite y documentar vías de acceso externas. |
| C13 | Micrófono | Probar captura con consentimiento y alternativa manual. |
| C14 | Whisper local | Transcribir en memoria con muestras sintéticas. |
| C15 | Modo museo | Activar arte al quedar inactivo y salir al recibir una tecla. |
| C16 | Sin conexión | Permitir práctica local y evitar doble consumo de saldo. |
| C17 | Docker Compose | Definir servicios y comprobar arranque y recuperación. |
| C18 | Integración | Probar el recorrido completo y los fallos de red. |

## Claude · Educación y diseño

| ID | Tarea | Entrega verificable |
| --- | --- | --- |
| CL01 | Acertijos matemáticos | Comprobar una única respuesta y distractores distintos. |
| CL02 | Lógica | Resolver relaciones de orden sin ambigüedad. |
| CL03 | Adivinanzas | Al menos 12 textos originales con dos pistas cada uno. |
| CL04 | Calendario y orden | Cubrir cambios de semana, ayer y pasado mañana. |
| CL05 | Dificultad | Definir progresión por nivel con ejemplos revisables. |
| CL06 | Clásicos | Registrar obra, autor, edición y derechos de cada fragmento. |
| CL07 | Lecturas | Preparar versiones breves por nivel. |
| CL08 | Comprensión | Preguntas, respuestas válidas y alternativas. |
| CL09 | Lectura oral | Comparar transcripciones y tolerar errores del reconocimiento. |
| CL10 | Pistas | Guiar el reintento sin revelar la solución. |
| CL11 | Datos | Revisar y ampliar el conjunto sintético sin mezclar particiones. |
| CL12 | Evaluación | Comparar modelos con validación y reservar la prueba final. |
| CL13 | Inicio | Diseñar la fila de apps con Spotify en el centro. |
| CL14 | Desafíos | Diseñar foco, opciones, pistas y estados de resultado. |
| CL15 | Panel parental | Prototipo de horarios, límites y excepciones. |
| CL16 | Arte | Catálogo con procedencia, atribución y licencia. |
| CL17 | Estadísticas | Mostrar progreso por nivel con datos ficticios. |
| CL18 | Entrenamiento | Decidir si aporta valor tras la evaluación y revisión humana. |

## Coordinación

- Primer tramo de Codex: C01 a C04, C06, C07 y prueba C13. Primer tramo de Claude: CL01 a CL04 y diseños CL13 y CL14. Los contratos públicos se acuerdan antes de integrar.
- Ramas propuestas para Codex: `codex/backend` y `codex/android-tv`. Para Claude: `claude/education`, `claude/ui-design` y `claude/datasets`.
- Usar directorios de trabajo separados. Integrar por cambios pequeños con las pruebas de la portada y una revisión de los archivos compartidos. Actualizar el estado al integrar cada entrega.
- Los límites definitivos por perfil y los minutos de recompensa siguen abiertos. No activar control real ni entrenamiento durante la demostración.
