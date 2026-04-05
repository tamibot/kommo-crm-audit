# Fase 3: Plan de Acción + Guía de Creación de Bots

## Propósito
Este documento es la guía de implementación. Contiene las mejoras propuestas y, para cada una, instrucciones paso a paso de qué crear y cómo hacerlo.

---

## 1. Mejoras Propuestas (Priorizadas)

### Matriz de Priorización

| # | Mejora | Impacto | Esfuerzo | Prioridad | Fase |
|---|--------|---------|----------|-----------|------|
| _Se completa con el análisis_ | | | | | |

**Criterios:**
- **P1 - Hacer ya:** Alto impacto + bajo esfuerzo
- **P2 - Planificar:** Alto impacto + alto esfuerzo
- **P3 - Quick win:** Bajo impacto + bajo esfuerzo
- **P4 - Evaluar:** Bajo impacto + alto esfuerzo

---

## 2. Mejoras Universales (Aplicar a TODOS los bots)

Estas mejoras se aplican siempre, sin importar el caso del cliente.

### 2.1 Siempre detener el bot antes de iniciar otro
```
❌ INCORRECTO:                    ✅ CORRECTO:
[Bot A] → Iniciar Bot B          [Bot A] → Iniciar Bot B → FIN Bot A
(Bot A sigue activo = duplicados)  (Bot A se detiene = limpio)
```

### 2.2 Agregar manejo de errores en envío de mensajes
Cada nodo `send_message` debe tener un `on_error` configurado para:
- Agregar nota interna: "Error en envío de mensaje"
- Crear tarea al responsable: "Contactar manualmente"
- NO detener el bot (continuar con la siguiente acción si es posible)

### 2.3 Agregar etiquetas de control de bots
Al inicio de cada bot:
- **Agregar etiqueta:** `bot_[nombre]_activo`
- **Condición inicial:** Verificar que NO tiene la etiqueta (evita re-ejecución)

Al final del bot:
- **Remover etiqueta:** `bot_[nombre]_activo`

### 2.4 Timer de respaldo en esperas de mensaje
Siempre que se espere un mensaje del contacto, agregar un timer de respaldo:
```
[Esperar] → Condición 1: Mensaje recibido → Continuar flujo normal
          → Condición 2: Timer 24h → Ruta alternativa (plantilla/tarea)
```

### 2.5 Notas de auditoría automáticas
Al inicio de cada bot, agregar una nota:
```
"Bot [nombre] ejecutado - {{current_date}}"
```
Esto permite trackear cuántas veces se ejecutó cada bot y cuándo.

---

## 3. Guía Paso a Paso: Crear un Bot Nuevo

### Template general para cualquier bot

#### Paso 1: Definir el propósito
- ¿Qué problema resuelve?
- ¿Cuándo se debe activar (trigger)?
- ¿En qué pipeline y etapa opera?
- ¿Qué debe pasar al final?

#### Paso 2: Verificar campos personalizados necesarios
Consultar la DB para ver si los campos que necesita el bot ya existen:
```sql
SELECT name, field_type, id FROM custom_fields
WHERE entity_type = 'leads'
ORDER BY name;
```

Si no existe un campo necesario, crearlo vía API:
```bash
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/custom_fields \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '[{"name": "NOMBRE_CAMPO", "type": "TIPO"}]'
```

Tipos disponibles: `text`, `numeric`, `checkbox`, `select`, `multiselect`, `date`, `date_time`, `url`, `textarea`, `radiobutton`, `price`, `monetary`

#### Paso 3: Verificar etapas necesarias
```sql
SELECT p.name AS pipeline, s.name AS etapa, s.id
FROM pipeline_statuses s
JOIN pipelines p ON p.id = s.pipeline_id
ORDER BY p.name, s.sort;
```

Si falta una etapa, crearla:
```bash
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/pipelines/PIPELINE_ID/statuses \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '[{"name": "NOMBRE_ETAPA", "sort": ORDEN, "color": "#COLOR"}]'
```

#### Paso 4: Verificar plantillas de WhatsApp (si aplica)
Si el bot enviará mensajes fuera de la ventana de 24h:
1. Crear plantilla en el panel del proveedor WABA
2. Categoría: **Utility** (transaccional) o **Marketing** (promocional)
3. Esperar aprobación de Meta (1-48 horas)
4. Configurar la plantilla en Kommo

#### Paso 5: Diseñar el flujo (diagrama Mermaid)
Antes de construir en Kommo, dibujar el flujo completo:
```mermaid
flowchart TD
    START([🟢 Inicio]) --> TAG_ON["Agregar tag: bot_X_activo"]
    TAG_ON --> NOTE["Nota: Bot X ejecutado"]
    NOTE --> MSG1["📨 Mensaje principal"]
    MSG1 --> WAIT{"⏳ Esperar respuesta<br/>+ Timer 24h"}
    WAIT -->|Respondió| ACTION["⚡ Mover etapa + Campo"]
    WAIT -->|Timer| TEMPLATE["📋 Plantilla WhatsApp"]
    ACTION --> TAG_OFF["Remover tag: bot_X_activo"]
    TEMPLATE --> TAG_OFF
    TAG_OFF --> FIN([🔴 Fin])
```

#### Paso 6: Construir en Kommo
1. Ir a **Configuración > Comunicaciones > Salesbot**
2. Crear nuevo bot con el nombre definido
3. Agregar nodos según el diagrama
4. Configurar cada nodo con los datos correctos (IDs de campos, etapas, etc.)
5. Configurar el **activador** (trigger)

#### Paso 7: Probar
1. Crear un lead de prueba
2. Disparar el trigger manualmente
3. Verificar que cada paso se ejecuta correctamente
4. Verificar que las etiquetas se agregan/remueven
5. Verificar que los campos se llenan correctamente

#### Paso 8: Exportar y validar
1. Exportar el bot como JSON
2. Ejecutar validación:
```bash
python scripts/validar_bot.py data/bots/nuevo_bot.json
```
3. Corregir errores si los hay
4. Re-exportar y re-validar hasta que pase

---

## 4. Ejemplos de Bots Comunes

### 4.1 Bot de Bienvenida / Primer Contacto
```mermaid
flowchart TD
    START([🟢 Trigger: Nuevo Lead]) --> TAG["tag: bot_bienvenida"]
    TAG --> MSG["📨 Hola {{contact.name}}, gracias por contactarnos..."]
    MSG --> WAIT{"⏳ Esperar respuesta<br/>Timer: 30 min"}
    WAIT -->|Respondió| MOVE["Mover a: Contactado"]
    WAIT -->|Timer| TASK["Crear tarea: Llamar lead"]
    MOVE --> UNTAG["Remover tag"]
    TASK --> UNTAG
    UNTAG --> FIN([🔴 Fin])
```

**Activador:** Nuevo lead creado en pipeline principal
**Campos que usa:** `contact.name`
**Etapas que mueve:** → "Contactado"

### 4.2 Bot de Seguimiento (Lead no responde)
```mermaid
flowchart TD
    START([🟢 Trigger: Lead en Contactado por 24h]) --> CHECK{"¿Tiene tag<br/>seguimiento_activo?"}
    CHECK -->|Sí| FIN1([🔴 Fin - ya tiene seguimiento])
    CHECK -->|No| TAG["tag: seguimiento_activo"]
    TAG --> TPL1["📋 Plantilla: Seguimiento 1"]
    TPL1 --> W1{"⏳ Esperar 48h"}
    W1 -->|Respondió| GOOD["Mover a: Calificado"]
    W1 -->|Timer| TPL2["📋 Plantilla: Seguimiento 2"]
    TPL2 --> W2{"⏳ Esperar 72h"}
    W2 -->|Respondió| GOOD
    W2 -->|Timer| COLD["Mover a: Lead Frío"]
    GOOD --> UNTAG["Remover tags"]
    COLD --> UNTAG
    UNTAG --> FIN([🔴 Fin])
```

**Activador:** Lead lleva 24h en etapa "Contactado" sin respuesta
**Plantillas WhatsApp necesarias:** 2 plantillas Utility
**Máximo intentos:** 2 (para no ser spam)

### 4.3 Bot de Calificación Automática
```mermaid
flowchart TD
    START([🟢 Trigger: Mensaje recibido]) --> VAL{"Validar respuesta"}
    VAL -->|Contiene email| SAVE_EMAIL["Guardar email en campo"]
    VAL -->|Contiene teléfono| SAVE_PHONE["Guardar teléfono"]
    VAL -->|Otro texto| ASK["📨 Preguntar dato faltante"]
    SAVE_EMAIL --> CHECK_COMPLETE{"¿Datos completos?"}
    SAVE_PHONE --> CHECK_COMPLETE
    ASK --> WAIT{"⏳ Esperar respuesta"}
    WAIT --> VAL
    CHECK_COMPLETE -->|Sí| QUALIFY["Mover a: Calificado"]
    CHECK_COMPLETE -->|No| ASK
    QUALIFY --> ASSIGN["Asignar responsable"]
    ASSIGN --> FIN([🔴 Fin])
```

**Activador:** Mensaje recibido de un lead en etapa "Nuevo"
**Validaciones:** email, phone
**Campos que llena:** `contact.email`, `contact.phone`

### 4.4 Bot de Notificación Interna
```mermaid
flowchart TD
    START([🟢 Trigger: Lead llega a Propuesta]) --> NOTIFY["📨 Mensaje interno al responsable"]
    NOTIFY --> TASK["Crear tarea: Preparar propuesta<br/>Deadline: 24h"]
    TASK --> NOTE["Nota: Propuesta solicitada"]
    NOTE --> FIN([🔴 Fin])
```

**Activador:** Lead cambia a etapa "Propuesta"
**Sin WhatsApp:** Solo acciones internas

---

## 5. Referencia Rápida de Acciones

| Acción | Handler | Para qué |
|--------|---------|----------|
| Enviar mensaje | `send_message` | Enviar mensaje por WhatsApp/canal |
| Esperar respuesta | `waits` (message) | Pausar hasta que el contacto responda |
| Esperar tiempo | `waits` (timer) | Pausar X segundos |
| Cambiar etapa | `action` → `change_status` | Mover lead a otra etapa |
| Establecer campo | `action` → `set_custom_fields` | Llenar un campo personalizado |
| Agregar etiqueta | `action` → `add_tag` | Marcar lead con etiqueta |
| Remover etiqueta | `action` → `remove_tag` | Quitar etiqueta del lead |
| Agregar nota | `action` → `add_note` | Escribir nota interna |
| Crear tarea | `action` → `create_task` | Asignar tarea al responsable |
| Asignar responsable | `action` → `set_responsible` | Cambiar responsable |
| Distribuir | `distribution` | Round robin entre variantes |
| Iniciar otro bot | `start` | Ejecutar otro Salesbot |
| Condición | `condition` | Bifurcar según datos |
| Validar | `validations` | Verificar formato de respuesta |
| Webhook | `webhook` / `widget_request` | Llamar servicio externo |
| Mensaje interno | `send_internal` | Notificar al equipo |

> Referencia completa en `docs/referencia_acciones_bot.md`

---

## 6. Creación de Infraestructura desde Terminal

### Crear campos personalizados
```bash
# Campo tipo texto
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/custom_fields \
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \
  -d '[{"name": "Fuente del Lead", "type": "text"}]'

# Campo tipo select con opciones
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/custom_fields \
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \
  -d '[{"name": "Estado Bot", "type": "select", "enums": [
    {"value": "Sin contactar"}, {"value": "En seguimiento"}, {"value": "Respondió"}
  ]}]'
```

### Crear etapas nuevas
```bash
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/pipelines/PIPELINE_ID/statuses \
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \
  -d '[{"name": "En Seguimiento Automático", "sort": 3, "color": "#ffcc00"}]'
```

### Crear pipeline completo
```bash
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/pipelines \
  -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \
  -d '[{"name": "Pipeline Automatizado", "sort": 2}]'
```

> Esto permite documentar exactamente qué se creó y reproducirlo si es necesario.
