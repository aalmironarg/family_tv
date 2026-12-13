# API local de Family TV

Prototipo de laboratorio para un hogar. No tiene autenticación, autorización parental, PIN ni control del dispositivo. Los identificadores de perfil no son credenciales. No exponer este prototipo a la red ni utilizar datos reales.

## Pruebas locales

Desde la raíz del repositorio, en Linux x86-64 con Python 3.11, soporte para venv y usuario sin privilegios, usá un entorno virtual propio.

    python3 -m venv .venv
    .venv/bin/python -m pip install -r backend/requirements-test.txt
    .venv/bin/python -B -m unittest backend.test_integracion -v
    .venv/bin/python -B -m backend.demo
    python3 -B -m unittest discover -s tests -v
    python3 -B datos_v1/pruebas.py

Las pruebas del backend crean una base descartable desde los binarios de pgserver y verifican que PostgreSQL no escuche por TCP. Usan un socket en un directorio temporal privado. Las peticiones viajan dentro del proceso con HTTPX y ASGI. El cierre de la prueba detiene la instancia. La versión de PostgreSQL incluida en pgserver sirve exclusivamente para este laboratorio. No se instala un servicio persistente.

## Interfaz

En backend.api, migrar(dsn) inicializa una base nueva con el esquema 001_inicial.sql. crear_app(dsn, premio=300, limite=3600) construye la aplicación. La función no abre puertos. Pasá un DSN privado desde el entorno de ejecución. No lo guardes en Git. Para consultar los contratos sin conectarte a una base ejecutá el siguiente comando.

    .venv/bin/python -c 'from backend.api import crear_app; import json; print(json.dumps(crear_app("").openapi(), ensure_ascii=False, indent=2))'

| Método y ruta | Cuerpo | Resultado |
| --- | --- | --- |
| POST /perfiles | {"nivel":2} | ID opaco del perfil y nivel 1 a 3 |
| POST /perfiles/{perfil}/retos | {"tipo":"serie"} | ID de reto y ficha pública |
| POST /perfiles/{perfil}/retos/{reto}/responder | {"opcion":"B"} | Acierto, pista si falla y crédito del reto en segundos |
| GET /perfiles/{perfil}/saldo | Sin cuerpo | Día, límite, tiempo ganado, usado y disponible, sesión activa |
| POST /perfiles/{perfil}/youtube | {"solicitud":"b38c95e0-f8f8-47e9-bddf-f0f6dc14db4b"} | Sesión con vencimiento fijado por el servidor |
| POST /perfiles/{perfil}/youtube/{sesion}/cerrar | Sin cuerpo | ID y fecha de cierre |

Se admiten cambios, serie, reparto, orden, calendario y adivinanza. Las opciones son números en el motor matemático y textos en el lógico. El cliente debe generar un UUID distinto por apertura y reutilizarlo en reintentos de esa misma apertura. Las letras válidas son A, B y C. La ficha no contiene solución, semilla, pista ni datos de corrección. El campo credito_s es el importe original del reto. Un reenvío devuelve el mismo importe sin volver a sumarlo. Consultá siempre el saldo del servidor.

## Reglas de esta demostración

- Saldo inicial cero. Por defecto cada acierto otorga cinco minutos hasta completar una hora compartida de YouTube por día. Ambos valores son parámetros del servidor en segundos. No se recupera cupo diario al consumir saldo. La recompensa se fija al emitir el reto y el límite se guarda al crear el día.
- Se aceptan reintentos sin premio ante errores. Una respuesta ya resuelta no se puede cambiar. El reto vence a medianoche en America/Argentina/Cordoba. Los minutos no se trasladan al día siguiente.
- Las operaciones del hogar usan una transacción con bloqueo de PostgreSQL. Solo hay una sesión simultánea. Si nadie informa el cierre, el servidor cobra hasta el vencimiento y contabiliza el cierre en la siguiente operación válida. Redondea las fracciones de segundo hacia arriba. Los premios posteriores no extienden la sesión abierta.
- Los errores de validación devuelven 422. Una sesión sin saldo devuelve 403. Un recurso ajeno o inexistente devuelve 404. Un conflicto devuelve 409 y un reto vencido devuelve 410.
- Pendientes antes de usarlo en casa: proteger las altas y los perfiles, limitar intentos, definir recompensas finales y verificar el control real de la aplicación en Android TV. El contador mide sesiones autorizadas. Todavía no mide la reproducción de YouTube.

## Laboratorio Android 0.6.0

Desde la raíz, con las dependencias indicadas, correr .venv/bin/python -B -m unittest backend.test_integracion backend.test_persistencia -v. Para un piloto manual, usar .venv/bin/python -B -m backend.piloto. PostgreSQL usa un socket Unix privado. Conserva datos en resultados/pg-piloto dentro del entorno de desarrollo. Al recrear el contenedor sin conservar ese directorio se pierde el saldo. Detener con Ctrl+C.

La API escucha únicamente en 127.0.0.1, puerto 18761. Para una prueba supervisada conectar un único dispositivo autorizado desde el mismo entorno con adb -s SERIAL reverse tcp:18761 tcp:18761. Al finalizar, retirar el puente con adb -s SERIAL reverse --remove tcp:18761. Otras aplicaciones del dispositivo podrían acceder durante la prueba. Usar solo perfiles ficticios. Antes de exponer a la red se requiere autenticación de dispositivo y transporte cifrado.

PUT /perfiles/{perfil} recibe nivel y permite vincular de nuevo el UUID guardado por la app. Otro nivel devuelve 409. El tipo lectura agrega titulo y texto a la ficha. El saldo y el consumo pertenecen a cada perfil. El tope de premios es conjunto. La regla de cinco minutos corresponde al servidor. El editor local sigue siendo un simulador. La prueba de lectura mide comprensión por opciones y no procesa voz.
