# Referencia Completa de Acciones del Salesbot de Kommo

> **Nota de medición (2026-07-30).** Los nombres marcados con ✅ y su frecuencia salen de
> inventariar **803 salesbots reales** de 2 cuentas Kommo distintas. Los marcados con 📕
> están documentados pero no aparecieron en esa muestra — pueden existir igual, solo que no
> los pudimos confirmar. Tres nombres de este documento estaban equivocados y se corrigen
> abajo: `condition` → `conditions`, `add_tag`/`remove_tag` → `set_tag`,
> `set_responsible` → `change_responsible_user`.

## Inventario medido

| Handler | Usos | Estado |
|---------|-----:|--------|
| `goto` | 1426 | ✅ |
| `send_message` | 1013 | ✅ |
| `action` | 367 | ✅ |
| `conditions` | 195 | ✅ |
| `waits` | 146 | ✅ |
| `distribution` | 18 | ✅ |
| `trigger` | 10 | ✅ |
| `start` | 10 | ✅ |
| `wait_answer` | 5 | ✅ |
| `list_message` | 5 | ✅ |
| `reaction` | 3 | ✅ |
| `validations` | 2 | ✅ |
| `send_internal` | 2 | ✅ |
| `webhook`, `widget_request`, `filter`, `find`, `show`, `buttons`, `preset`, `meta` | 0 | 📕 |

| Acción (`handler: "action"`) | Usos | Estado |
|------------------------------|-----:|--------|
| `change_status` | 128 | ✅ |
| `set_custom_fields` | 94 | ✅ |
| `change_responsible_user` | 79 | ✅ |
| `add_note` | 49 | ✅ |
| `set_tag` | 14 | ✅ |
| `change_conversation_status` | 3 | ✅ |
| `create_task`, `set_budget`, `create_lead`, `link_contact`, `link_company`, `complete_task`, `accept_unsorted`, `decline_unsorted`, `send_email`, `subscribe_user`, `unsubscribe_user`, `add_tag`, `remove_tag`, `set_responsible` | 0 | 📕 |


## Estructura de un Bot (JSON)

Cada bot de Kommo se exporta como JSON con esta estructura principal:
```json
{
  "type_functionality": 0,
  "model": {
    "text": "{...}",       // Lógica del bot (JSON stringificado)
    "name": "Nombre del Bot",
    "positions": "[...]",   // Posiciones visuales de los nodos
    "type": 2
  }
}
```

Dentro de `model.text` se encuentran los **pasos numerados** (steps) del bot, donde cada paso contiene acciones (`question`) con un `handler` que define qué hace.

> El export de la UI viene envuelto en `{"model": {...}}`, pero el API interno
> (`/private/api/v2/json/salesbot/list`) lo devuelve **plano**: `{"id", "name", "text",
> "positions", "settings"}`. Un parser robusto debe aceptar las dos formas.

---

## Handlers (Acciones) Disponibles

### 1. `send_message` - Enviar Mensaje
Envía un mensaje al contacto a través de un canal de comunicación.

```json
{
  "handler": "send_message",
  "params": {
    "tag": "",
    "text": "Hola {{contact.name}}, ¿cómo estás?",
    "type": "external",
    "recipient": {
      "type": "all_contacts",
      "way_of_communication": "over_all"
    },
    "chat_sources": [{"id": 37358}],
    "is_in_starting_block": false,
    "create_chat_if_not_exists": true
  }
}
```

**Parámetros clave:**
| Parámetro | Descripción |
|-----------|-------------|
| `text` | Contenido del mensaje (acepta variables `{{...}}`) |
| `type` | `"external"` (canal externo como WhatsApp) o `"internal"` (nota interna) |
| `recipient.type` | `"all_contacts"` o `"responsible"` (usuario responsable) |
| `recipient.way_of_communication` | `"over_all"` (cualquier canal) o ID de canal específico |
| `chat_sources` | Array con IDs de las fuentes de chat habilitadas |
| `create_chat_if_not_exists` | Si crear un chat nuevo si no existe |

**Notas importantes:**
- Si se usa WhatsApp, debe respetar la **regla de las 24 horas** (ver reglas_whatsapp.md)
- Los mensajes fuera de la ventana de 24h requieren **plantillas aprobadas**
- Las variables disponibles se listan más abajo

---

### 2. `waits` - Esperar Evento
Pausa el bot hasta que ocurra un evento específico.

```json
{
  "handler": "waits",
  "params": {
    "logic": "or",
    "conditions": [
      {
        "event": {"action": "received", "source": "message"},
        "action": {"step": 2, "type": "question"}
      }
    ]
  }
}
```

**Tipos de eventos (`event`):**

| source | action | Descripción |
|--------|--------|-------------|
| `"message"` | `"received"` | Se recibió un mensaje del contacto |
| `"timer"` | `"ended"` | Se cumplió el temporizador (delay en segundos) |
| `"status"` | `"changed"` | Cambió la etapa del lead |
| `"task"` | `"completed"` | Se completó una tarea |
| `"field"` | `"changed"` | Cambió un campo del lead/contacto |

**Ejemplo: Esperar 60 segundos:**
```json
{
  "event": {"delay": 60, "action": "ended", "source": "timer"},
  "action": {"step": 3, "type": "question"}
}
```

**Ejemplo: Esperar respuesta del contacto:**
```json
{
  "event": {"action": "received", "source": "message"},
  "action": {"step": 2, "type": "question"}
}
```

**Lógica:**
- `"or"` → Se activa si **cualquiera** de las condiciones se cumple
- `"and"` → Se activa solo si **todas** las condiciones se cumplen

---

### 3. `action` - Ejecutar Acción
Realiza una acción sobre el lead, contacto o entidad.

#### 3a. `change_status` - Cambiar Etapa del Lead
```json
{
  "handler": "action",
  "params": {
    "name": "change_status",
    "params": {
      "value": 75192363,
      "pipeline_id": 9778995
    }
  }
}
```

| Parámetro | Descripción |
|-----------|-------------|
| `value` | ID de la etapa destino |
| `pipeline_id` | ID del pipeline |

> **IMPORTANTE:** Los IDs de etapas y pipelines se obtienen con `GET /api/v4/leads/pipelines`. Cada bot usa IDs específicos del CRM del cliente.

#### 3b. `set_custom_fields` - Establecer Campo Personalizado
```json
{
  "handler": "action",
  "params": {
    "name": "set_custom_fields",
    "params": {
      "type": "lead",
      "value": "valor_nuevo",
      "value_type": "value",
      "custom_field": "{{lead.cf.1248115}}"
    }
  }
}
```

| Parámetro | Descripción |
|-----------|-------------|
| `type` | `"lead"`, `"contact"`, `"company"` |
| `value` | Valor a asignar |
| `value_type` | `"value"` (directo) o `"variable"` (dinámico) |
| `custom_field` | Referencia al campo (`{{lead.cf.ID}}`) |

#### 3c. `set_tag` - Etiquetar ✅
En las cuentas medidas la acción es **`set_tag`** (una sola), no el par
`add_tag` / `remove_tag`.

```json
{
  "handler": "action",
  "params": {
    "name": "set_tag",
    "params": {
      "type": "lead",
      "tag_name": "bot_contactado"
    }
  }
}
```

#### 3e. `add_note` - Agregar Nota
```json
{
  "handler": "action",
  "params": {
    "name": "add_note",
    "params": {
      "type": "lead",
      "text": "Bot ejecutado el {{date}}"
    }
  }
}
```

#### 3f. `create_task` - Crear Tarea
```json
{
  "handler": "action",
  "params": {
    "name": "create_task",
    "params": {
      "text": "Hacer seguimiento",
      "complete_till": 86400,
      "task_type": "follow_up"
    }
  }
}
```

#### 3g. `change_responsible_user` - Asignar Responsable ✅
El nombre observado es **`change_responsible_user`**, no `set_responsible`.

```json
{
  "handler": "action",
  "params": {
    "name": "change_responsible_user",
    "params": {
      "user_id": 12345
    }
  }
}
```

---

### 4. `distribution` - Distribución
Distribuye el flujo entre múltiples caminos.

```json
{
  "handler": "distribution",
  "params": {
    "type": "round_robin",
    "seed_id": "uuid-unico",
    "variants": [
      {"step": 6, "type": "question"},
      {"step": 7, "type": "finish"}
    ]
  }
}
```

**Tipos de distribución:**

| Tipo | Descripción |
|------|-------------|
| `round_robin` | Alterna equitativamente entre las variantes |
| `random` | Selecciona aleatoriamente |
| `weighted` | Distribución por pesos (porcentajes) |

---

### 5. `start` - Iniciar Otro Bot
Ejecuta otro Salesbot desde el bot actual.

```json
{
  "handler": "start",
  "params": {
    "bot": 59965
  }
}
```

| Parámetro | Descripción |
|-----------|-------------|
| `bot` | ID del bot a iniciar |

> **ADVERTENCIA CRÍTICA:** Si se inicia otro bot sin detener el actual, ambos quedarán activos simultáneamente. Esto puede causar mensajes duplicados o conflictos. **Siempre asegurarse de que el bot actual termine (handler `_stop`) después de iniciar otro.**

---

### 6. `goto` - Ir a Paso
Navega a otro paso del bot.

```json
{
  "handler": "goto",
  "params": {
    "step": 4,
    "type": "question"
  }
}
```

---

### 7. `conditions` - Condición / Bifurcación ✅
Evalúa una condición y dirige el flujo.

> **El handler es `conditions`, en plural.** Y el salto de salida no va al lado del bloque:
> va **adentro de `params.result[]`**, como una lista de handlers. Payload real observado:

```json
{
  "handler": "conditions",
  "params": {
    "logic": "and",
    "conditions": [
      {
        "term1": "{{cf.talk.nps}}",
        "term2": {"from": 7, "to": 10},
        "operation": "in_range"
      }
    ],
    "result": [
      {"handler": "goto", "params": {"step": 6, "type": "question"}}
    ]
  }
}
```

Los términos son `term1` / `term2` / `operation` (no `field` / `operator` / `value`).
Operación vista live: `in_range`, con `term2` como `{"from": N, "to": M}`.

**Operadores disponibles:**
| Operador | Descripción |
|----------|-------------|
| `equals` | Igual a |
| `not_equals` | No igual a |
| `contains` | Contiene |
| `not_contains` | No contiene |
| `filled` | Campo tiene valor |
| `not_filled` | Campo está vacío |
| `greater` | Mayor que |
| `less` | Menor que |

---

### 8. `webhook` - Llamar Webhook
Envía datos a una URL externa.

```json
{
  "handler": "webhook",
  "params": {
    "url": "https://api.ejemplo.com/hook",
    "method": "POST",
    "headers": {"Content-Type": "application/json"},
    "body": "{\"lead_id\": \"{{lead.id}}\"}"
  }
}
```

---

### 9. `validations` - Validar Respuesta del Usuario
Valida la respuesta del contacto contra criterios.

```json
{
  "handler": "validations",
  "params": {
    "type": "email",
    "on_valid": {"step": 5, "type": "question"},
    "on_invalid": {"step": 6, "type": "question"}
  }
}
```

**Tipos de validación disponibles:**
| Tipo | Descripción |
|------|-------------|
| `equals` | Texto exacto |
| `contains` | Contiene texto |
| `phone` | Formato de teléfono |
| `email` | Formato de email |
| `regex` | Expresión regular |
| `numeric_range` | Rango numérico |

---

### 10. `send_internal` - Mensaje Interno al Equipo
Envía notificación interna a un miembro del equipo.

```json
{
  "handler": "send_internal",
  "params": {
    "user_id": 12345,
    "text": "Lead {{lead.name}} requiere atención"
  }
}
```

---

### 11. `widget_request` - Webhook con JWT
Envía POST a URL externa con validación JWT. Timeout de **2 segundos**, requiere respuesta HTTP 200.

```json
{
  "handler": "widget_request",
  "params": {
    "url": "https://api.ejemplo.com/webhook",
    "data": {"lead_id": "{{lead.id}}", "contact": "{{contact.name}}"}
  }
}
```

---

### 12. Acciones adicionales en nodo `action`

| Acción | Descripción |
|--------|-------------|
| `set_budget` | Establecer presupuesto del lead |
| `create_lead` | Crear un nuevo lead |
| `link_contact` | Vincular contacto a lead |
| `link_company` | Vincular empresa a lead |
| `complete_task` | Completar una tarea |
| `accept_unsorted` | Aceptar lead sin clasificar |
| `decline_unsorted` | Rechazar lead sin clasificar |
| `change_conversation_status` | Cambiar estado de conversación |
| `send_email` | Enviar email (basado en plantilla) |
| `subscribe_user` | Suscribir usuario |
| `unsubscribe_user` | Desuscribir usuario |

---

### 13. `_start` y `_stop` - Inicio y Fin
Nodos especiales que marcan el inicio y fin del bot.

```json
// Inicio
{"handler": "_start", "params": []}

// Fin
{"handler": "_stop", "params": []}
```

---

## Variables Disponibles en Bots

### Variables de Lead
| Variable | Descripción |
|----------|-------------|
| `{{lead.id}}` | ID del lead |
| `{{lead.name}}` | Nombre del lead |
| `{{lead.price}}` | Precio/valor del lead |
| `{{lead.responsible}}` | Responsable del lead |
| `{{lead.status}}` | Etapa actual |
| `{{lead.pipeline}}` | Pipeline actual |
| `{{lead.cf.FIELD_ID}}` | Campo personalizado por ID |
| `{{lead.tags}}` | Etiquetas del lead |

### Variables de Contacto
| Variable | Descripción |
|----------|-------------|
| `{{contact.name}}` | Nombre del contacto |
| `{{contact.phone}}` | Teléfono |
| `{{contact.email}}` | Email |
| `{{contact.cf.FIELD_ID}}` | Campo personalizado |
| `{{contact.responsible}}` | Responsable |

### Variables de Sistema
| Variable | Descripción |
|----------|-------------|
| `{{current_date}}` | Fecha actual |
| `{{origin}}` | Origen del lead |
| `{{message_text}}` | Texto del último mensaje recibido |
| `{{message_text.email}}` | Email extraído del último mensaje |
| `{{message_text.phone}}` | Teléfono extraído del último mensaje |
| `{{lead.responsible.name}}` | Nombre del responsable del lead |
| `{{lead.responsible.email}}` | Email del responsable |
| `{{rand}}` | Número aleatorio |
| `{{short_rand}}` | Número aleatorio corto |

> **Límite:** El JSON total de un bot no puede exceder **64KB**.

---

## Tipos de Nodos Visuales (positions)

| type | Descripción |
|------|-------------|
| `"start"` | Nodo de inicio del bot |
| `"question"` | Nodo de acción (mensaje, condición, espera, etc.) |
| `"finish"` | Nodo de fin del bot |
| `"static"` | Nodo estático (trigger/activador) |

### ⚠️ `type` en los saltos: `question` vs `finish`

Este `type` también aparece en cada destino de salto, y **cambia qué significa el `step`**:

```json
{"handler": "goto", "params": {"step": 14, "type": "finish"}}
```

Eso **no** apunta al paso 14. Los bloques de fin llevan un contador propio, independiente
del de los pasos. Un validador que cruce ese `step` contra la lista de pasos numerados va a
reportar falsos "salta a un paso inexistente" y falsos "posible bucle" en bots que están
perfectamente sanos.

Lo mismo vale para los destinos anidados: `waits` → `conditions[].action{step,type}`,
`conditions` → `result[].params{step,type}`, y el `on_error` de `send_message`. **Solo hay
que validar contra los pasos los destinos con `type: "question"`.**

---

## Buenas Prácticas para Bots

### 1. Siempre detener el bot antes de iniciar otro
```
[Bot A] → ... → [Iniciar Bot B] → [FIN Bot A]
```
Si no se detiene Bot A, ambos quedan activos y pueden enviar mensajes duplicados.

### 2. Agregar notas de auditoría
Incluir una acción `add_note` al inicio de cada bot para trackear ejecuciones.

### 3. Usar etiquetas para control
- Agregar etiqueta al entrar al bot: `bot_X_activo`
- Remover etiqueta al salir: `bot_X_activo`
- Condición al inicio: solo ejecutar si NO tiene `bot_X_activo`

### 4. Manejar errores en envío de mensajes
Siempre configurar `on_error` en `send_message` para manejar fallos de entrega.

### 5. Respetar la ventana de 24 horas
Si el contacto no ha escrito en las últimas 24 horas, usar plantillas aprobadas de WhatsApp.
