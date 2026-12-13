# Family TV · Guía de diseño para TV

Guía breve para las tareas CL13 (inicio) y CL14 (desafíos). Es una propuesta de diseño, no una implementación. Ver [Contexto](../CONTEXTO.md) y [Tablero](TAREAS.md).

## Lienzo y medidas

- Lienzo de diseño: **960 × 540 dp** (equivale a 1920 × 1080 px a 320 dpi). Diseñar en dp y dejar que Compose for TV escale.
- Margen seguro: 48 dp a los lados y 27 dp arriba y abajo. Nada interactivo fuera de esa zona.
- Grilla de 12 columnas con separación de 16 dp. Espaciado en múltiplos de 8 dp.
- Tipografía legible a 3 m: títulos 32–40 sp, texto de lectura 24–28 sp, botones y opciones 22–24 sp, nada por debajo de 16 sp. Máximo unas 45 letras por línea en la lectura.

## Paleta y fondo

- Fondo **azul noche** (referencia `#0E1A33`), con un degradado suave hacia `#1B2B4F` en la parte inferior.
- **Ilustración de paisaje** en el tercio superior: colinas, cielo con estrellas o luna, trazo simple y colores apagados para no competir con el contenido. Debe ser original o con licencia registrada.
- Texto principal `#F4F1E8` sobre el fondo. Contraste mínimo 7:1 para texto de lectura y 4,5:1 para el resto.
- Acento de foco cálido (referencia `#FFC857`). Verde suave para acierto y ámbar para reintento; nunca rojo intenso ni sonidos de castigo.

## Inicio · fila de aplicaciones

Fila centrada en el tercio medio, con este orden fijo:

| Posición | App | Tarjeta |
| --- | --- | --- |
| 1 | Netflix | 160 × 90 dp |
| 2 | Disney+ | 160 × 90 dp |
| 3 | **Spotify** | **240 × 135 dp, al centro y protagonista** |
| 4 | YouTube | 160 × 90 dp |
| 5 | YouTube Music | 160 × 90 dp |

- El foco inicial cae en Spotify. Las otras cuatro quedan alineadas por su centro vertical.
- YouTube muestra debajo el saldo de minutos del día (dato que viene del servidor; la TV no lo calcula).
- Si una app no está instalada, la tarjeta se ve atenuada con el texto «No disponible» y no se puede abrir.
- No aparecen otras apps ni juegos. Arriba a la derecha, el perfil activo (avatar ilustrado, sin nombre real) y el acceso adulto con PIN.
- Debajo de la fila, tres accesos: **Retos**, **Lectura** y **Galería**.

## Foco visible

- Siempre hay un único elemento con foco y siempre se ve.
- Foco = borde de 4 dp en el color de acento + escala 1,08 + sombra suave. Nunca depender solo del color: sumar borde y escala.
- Transición de 150 ms. Sin animaciones que distraigan durante la lectura.
- Al volver a una pantalla, el foco regresa al último elemento usado.

## Panel de retos

- Arriba: tipo de reto y nivel. Al centro: la consigna en 28–32 sp, hasta tres líneas.
- Abajo: tres opciones grandes **A, B y C** en fila (cada una ≥ 240 × 72 dp), con la letra visible.
- Estados: *pregunta*, *enviando* (indicador breve), *acierto* (mensaje cálido y minutos sumados si corresponde), *reintento* (pista amable, sin indicar la letra ni la solución) y *sin conexión* (permitir práctica sin acreditar).
- La pantalla solo recibe consigna y opciones. La corrección la hace el servidor.

## Lectura

- Título arriba; texto en bloque centrado de hasta 640 dp de ancho, 26 sp, interlineado 1,5.
- Botón «Escuchar mi lectura» para la lectura oral (pendiente de confirmar el micrófono) y alternativa manual siempre disponible.
- Después del texto, la pregunta de comprensión con tres opciones, igual que en el panel de retos.
- Lectura, retos y galería no consumen saldo.
- Datos de muestra en [`ejemplos/lecturas.json`](../ejemplos/lecturas.json).

## Galería (modo museo)

- Obra a pantalla casi completa sobre fondo azul noche, con ficha discreta abajo: título, autor, año y contexto breve.
- Se activa por inactividad y se sale con cualquier tecla. Solo obras con procedencia y licencia registradas.

## Mandos

- Control remoto: **flechas** para moverse, **OK** para elegir, **Atrás** para volver un nivel. Desde el inicio, Atrás no sale de la app.
- Todo se puede usar sin voz ni teclado. Ninguna acción depende de mantener apretado un botón.
- Leyenda de mandos fija abajo a la izquierda en 16 sp: «◀ ▶ Mover · OK Elegir · Atrás Volver».
- No se promete bloqueo efectivo: botones HOME, Assistant o Cast pueden salir del launcher.

## Notas sobre contenidos

- Las historias de `ejemplos/lecturas.json` son **versiones libres** y suavizadas de fábulas de Esopo (dominio público), escritas para este proyecto. **Requieren revisión humana** de texto, dificultad por nivel, preguntas, distractores y pistas antes de usarse con chicos. Falta registrar edición de referencia y derechos (CL06).
- Los campos `correcta` y `pista` del ejemplo son datos de servidor. **Las claves de respuesta quedan solo en el servidor**: la TV recibe título, texto, pregunta y opciones; la pista llega recién tras un error y nunca revela la respuesta.
- Sin datos personales, nombres reales ni audios en diseños, maquetas o capturas.
