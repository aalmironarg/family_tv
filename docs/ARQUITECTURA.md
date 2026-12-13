# Arquitectura de Family TV

[Volver a la portada](../README.md) · [Editar el diagrama Mermaid](arquitectura.mmd) · [Ver tareas](TAREAS.md)

## Diseño del sistema

El motor de Python ya funciona de forma independiente. El resto de los componentes del diagrama y sus conexiones forman parte del diseño propuesto. El servidor puede ejecutarse en una máquina virtual con Docker sobre Proxmox.

```mermaid
flowchart TD
    subgraph cliente["Android TV · previsto"]
        tv["Family TV · Kotlin"]
        cache["Retos sin conexión"]
        art["Modo museo"]
        apps["Apps de entretenimiento"]
        tv --> cache
        tv --> art
        tv -->|Acceso sujeto a validación| apps
    end
    subgraph servidor["Servidor local · Proxmox y Docker"]
        api["API · FastAPI"]
        motor["Motor matemático · Python"]
        reglas["Perfiles, tiempo y recompensas"]
        voz["Lectura oral · Whisper"]
        db[("PostgreSQL")]
        api -->|Generar y corregir| motor
        api -->|Autorizar sesión| reglas
        api -->|Transcribir en memoria| voz
        reglas --> db
    end
    panel["Panel parental"] -->|Políticas| api
    tv <-->|Ficha y respuesta| api
    classDef actual fill:#D1FAE5,stroke:#087964,color:#064E3B,stroke-width:2px
    classDef previsto fill:#EFF6FF,stroke:#3766A8,color:#17365E,stroke-dasharray:5 3
    class motor actual
    class tv,cache,art,apps,api,reglas,voz,db,panel previsto
```

| Componente | Estado | Responsabilidad |
| --- | --- | --- |
| [Motor matemático](../familytv/motor.py) | Implementado | Generar y corregir cambios de cantidad, series y repartos. |
| [Datos y evaluador](../datos_v1/LEEME.md) | Implementado | Validar los ejemplos sintéticos y comparar modelos de forma opcional. |
| Android TV | Pendiente | Elegir perfil, mostrar desafíos, abrir apps y mostrar arte en reposo. |
| FastAPI y PostgreSQL | Pendiente | Conservar la solución privada, registrar sesiones y calcular minutos disponibles. |
| Panel parental | Pendiente | Configurar PIN, aplicaciones, horarios y límites. |
| Voz local | Por validar | Comprobar el acceso al micrófono y comparar la lectura con el texto sin conservar audio. |

## Recorrido propuesto de una respuesta

```mermaid
sequenceDiagram
    participant TV as Android TV
    participant API as API local
    participant M as Motor educativo
    participant DB as Registro de tiempo
    TV->>API: Solicitar reto para el perfil
    API->>M: Generar reto
    M-->>API: Reto con solución privada
    API-->>TV: Identificador opaco y ficha pública
    TV->>API: Identificador y opción elegida
    API->>M: Corregir opción
    alt Respuesta incorrecta
        M-->>API: Pista
        API-->>TV: Permitir reintento
    else Respuesta correcta
        M-->>API: Acierto
        API->>DB: Registrar una vez y aplicar el límite diario
        DB-->>API: Saldo disponible
        API-->>TV: Mostrar saldo y aplicaciones habilitadas
    end
```

- La ficha pública contiene tipo, nivel, consigna y opciones. El identificador de sesión se agregará por separado. La solución y la semilla se mantienen en el servidor.
- Una respuesta repetida no debe volver a sumar minutos. Una sesión concurrente tampoco debe ampliar el máximo diario. Las reglas tienen que sobrevivir a reinicios y al cambio de día.
- La caché permitirá practicar sin conexión. Queda por definir cómo reconciliar el saldo al recuperar la red antes de autorizar nuevos consumos.

## Evaluación local de texto

Este circuito se puede ejecutar independientemente de la aplicación. Ollama es opcional y requiere configuración externa. El evaluador envía la consigna y compara la salida localmente con la referencia.

```mermaid
flowchart LR
    datos["600 ejemplos sintéticos"] --> pruebas["Validación local"]
    datos --> evaluador["Evaluador"]
    evaluador -->|Solo consigna| ollama["Ollama"]
    ollama -->|Respuesta| evaluador
    evaluador --> revision["Resultados y revisión humana"]
```

Open WebUI sirve para exploración manual. Ningún modelo decide por sí mismo si se concede tiempo. El repositorio incluye [una comparación preliminar](../datos_v1/comparacion.md), sin pesos entrenados ni grabaciones.

## Pruebas necesarias en el televisor

1. Verificar con una aplicación independiente el micrófono del control remoto. Si falla, ofrecer una pregunta de comprensión o una alternativa manual. El diseño prevé procesar el audio en memoria y descartarlo.
2. Probar accesos por control remoto, botón de inicio, asistente de voz y Cast. Ocultar un icono no demuestra que se haya bloqueado una aplicación.
3. Confirmar cómo se contabilizan los 60 minutos diarios de YouTube y si el saldo se comparte entre perfiles. Verificar el corte a medianoche y la recuperación tras desconexiones.
4. Validar foco, legibilidad y navegación con flechas, OK y Atrás. Probar el modo museo con obras autorizadas, créditos y temporizador de inactividad.
