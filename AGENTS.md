# Family TV · Instrucciones del proyecto

Trabajá en español rioplatense. Leé CONTEXTO.md, ESTADO.md y datos_v1/LEEME.md al empezar. Conservá los cambios del usuario. Entregá trabajo incremental, reproducible, con pruebas y un resumen breve de lo que verificaste. Antes de terminar actualizá ESTADO.md con avances, bloqueos y próximo paso. No marques una tarea como terminada si solo escribiste un plan.

## Alcance
- El único espacio de desarrollo autorizado es este repositorio. No accedas a Proxmox, SSH, la TV real, los demás servicios, montajes del host ni al socket de Docker. La comunicación prevista para pruebas de IA es la API interna de Ollama. No cambies los modelos instalados.
- No abras puertos, no despliegues a producción ni cambies permisos del host. No pidas credenciales. No subas código a repositorios remotos sin indicación expresa. No cambies la configuración de Codex ni el aislamiento para sortear un error. No uses opciones que deshabiliten la protección del entorno.
- Solo datos sintéticos. Nunca vuelques chats, nombres reales, audios de menores o secretos en código, logs, Git, servicios de IA o pruebas. No registres claves de respuesta en la vista que recibe el chico.
- No hagas entrenamiento, gastos, ejecuciones periódicas, descargas grandes ni tareas indefinidas sin nueva indicación. Si una dependencia o la red no está disponible, mantené pruebas locales y documentá la limitación.
- Separá generación de texto y validación determinista. Nunca delegues a un LLM el cálculo final, la concesión de minutos o un bloqueo real. Conservá los datos originales y dejá test reservado para la evaluación final.
- Si no hay nueva consigna, abordá únicamente el primer hito pendiente de ESTADO.md. No inventes detalles operativos ni supongas que tenés acceso a hardware. Usá Git local. No hagas push. No borres archivos ajenos.
- Verificá los cambios con pruebas locales. Para los datos usá python3 -B datos_v1/pruebas.py. Para el motor usá python3 -B -m unittest discover -s tests -v. No es necesario ejecutar Ollama para el primer hito.
