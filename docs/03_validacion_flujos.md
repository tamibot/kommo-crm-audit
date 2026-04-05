# Fase 4: Validación de Flujos

## Propósito
Cuando un bot se crea o modifica siguiendo la guía de implementación, se exporta como JSON y se pasa por un proceso de validación automática. Esto asegura que el bot cumple con las reglas de calidad antes de activarlo.

---

## Proceso de Validación

```mermaid
flowchart TD
    A["Bot creado en Kommo"] --> B["Exportar como JSON"]
    B --> C["Guardar en data/bots/"]
    C --> D["python scripts/validar_bot.py bot.json"]
    D --> E{"¿Pasó validación?"}
    E -->|✅ PASS| F["Bot aprobado"]
    F --> G["Activar en Kommo"]
    G --> H["Documentar en DB"]
    E -->|❌ FAIL| I["Revisar reporte de errores"]
    I --> J["Corregir en Kommo"]
    J --> B
```

---

## Reglas de Validación

### Nivel 1: Estructura (Crítico)
Verificar que el JSON tiene la estructura válida de un Salesbot.

| # | Regla | Descripción | Severidad |
|---|-------|-------------|-----------|
| 1.1 | JSON válido | El archivo se parsea correctamente | CRÍTICO |
| 1.2 | Estructura model | Tiene `model.text`, `model.name`, `model.positions` | CRÍTICO |
| 1.3 | Pasos numéricos | Los pasos están numerados secuencialmente | CRÍTICO |
| 1.4 | Handlers válidos | Solo usa handlers reconocidos | CRÍTICO |
| 1.5 | Tiene inicio y fin | Existe nodo `_start` y al menos un `_stop` | CRÍTICO |

### Nivel 2: Integridad de Referencias (Alto)
Verificar que todo lo que referencia el bot existe en el CRM.

| # | Regla | Descripción | Severidad |
|---|-------|-------------|-----------|
| 2.1 | Campos existen | Todo `{{lead.cf.XXXXX}}` referencia un campo real en la DB | ALTO |
| 2.2 | Etapas existen | Todo `change_status` referencia una etapa real en la DB | ALTO |
| 2.3 | Pipelines existen | Todo `pipeline_id` referencia un pipeline real | ALTO |
| 2.4 | Bots referenciados | Todo `start` (bot) referencia un bot que existe | ALTO |
| 2.5 | Chat sources válidos | Los `chat_sources` son IDs válidos | MEDIO |

### Nivel 3: Buenas Prácticas (Medio)
Verificar que el bot sigue las mejores prácticas.

| # | Regla | Descripción | Severidad |
|---|-------|-------------|-----------|
| 3.1 | Stop después de start | Si inicia otro bot, se detiene después | ALTO |
| 3.2 | on_error en send_message | Todos los envíos tienen manejo de error | MEDIO |
| 3.3 | Timer en waits | Las esperas de mensaje tienen timer de respaldo | MEDIO |
| 3.4 | Etiquetas de control | El bot agrega/remueve etiqueta de control | BAJO |
| 3.5 | Nota de auditoría | El bot agrega nota de ejecución | BAJO |

### Nivel 4: WhatsApp (Alto si aplica)
Verificar reglas de WhatsApp Business.

| # | Regla | Descripción | Severidad |
|---|-------|-------------|-----------|
| 4.1 | Ventana 24h | Mensajes libres solo si hay espera previa de mensaje | ALTO |
| 4.2 | Plantillas | Mensajes después de timer >24h usan plantilla | ALTO |
| 4.3 | Máximo seguimientos | No más de 3 mensajes de seguimiento | MEDIO |
| 4.4 | Espaciado | Seguimientos espaciados mínimo 24h | MEDIO |

### Nivel 5: Lógica (Medio)
Verificar coherencia lógica del flujo.

| # | Regla | Descripción | Severidad |
|---|-------|-------------|-----------|
| 5.1 | Sin bucles infinitos | No hay ciclos sin condición de salida | ALTO |
| 5.2 | Todos los caminos terminan | Toda ruta llega a un `_stop` | MEDIO |
| 5.3 | Sin pasos huérfanos | No hay pasos que no se ejecutan nunca | BAJO |
| 5.4 | Sin pasos duplicados | No hay acciones redundantes | BAJO |

---

## Formato del Reporte de Validación

```
═══════════════════════════════════════════════════════════
  REPORTE DE VALIDACIÓN - [nombre_del_bot.json]
  Fecha: YYYY-MM-DD HH:MM
═══════════════════════════════════════════════════════════

📋 INFORMACIÓN DEL BOT
  Nombre: [Nombre]
  Pasos: [X]
  Usa WhatsApp: Sí/No
  Llama otros bots: Sí/No

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ NIVEL 1: ESTRUCTURA
  [PASS] 1.1 JSON válido
  [PASS] 1.2 Estructura model correcta
  [PASS] 1.3 Pasos numéricos secuenciales
  [PASS] 1.4 Handlers válidos
  [PASS] 1.5 Tiene inicio y fin

✅ NIVEL 2: INTEGRIDAD DE REFERENCIAS
  [PASS] 2.1 Campo lead.cf.1248115 → "Fuente" (existe)
  [FAIL] 2.2 Etapa 75192363 → NO ENCONTRADA EN DB
  [PASS] 2.3 Pipeline 9778995 → "Ventas" (existe)

❌ NIVEL 3: BUENAS PRÁCTICAS
  [FAIL] 3.1 Bot inicia #59965 pero NO se detiene después
  [FAIL] 3.2 send_message en paso 0 sin on_error
  [PASS] 3.3 Waits tienen timer de respaldo
  [WARN] 3.4 Sin etiquetas de control

⚠️  NIVEL 4: WHATSAPP
  [WARN] 4.1 Posible envío fuera de ventana 24h en paso 0

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 RESULTADO: FAIL ❌ (2 errores, 2 advertencias)

🔧 CORRECCIONES NECESARIAS:
  1. [CRÍTICO] Verificar que la etapa 75192363 existe en el CRM
     → Consultar: SELECT * FROM pipeline_statuses WHERE id = 75192363
  2. [ALTO] Agregar nodo _stop DESPUÉS de iniciar bot #59965
     → En el paso 6, después del handler "start", agregar goto → finish
  3. [MEDIO] Agregar on_error al send_message del paso 0
  4. [BAJO] Agregar etiquetas de control al inicio/fin del bot

═══════════════════════════════════════════════════════════
```

---

## Uso

```bash
# Validar un bot específico
python scripts/validar_bot.py data/bots/mi_bot.json

# Validar todos los bots en un directorio
python scripts/validar_bot.py data/bots/

# Validar con conexión a DB (verifica campos/etapas)
python scripts/validar_bot.py data/bots/mi_bot.json --db

# Generar reporte en archivo
python scripts/validar_bot.py data/bots/mi_bot.json --output data/validaciones/
```

---

## Ciclo de Validación

```
1. Crear/modificar bot en Kommo
2. Exportar JSON
3. Validar con script
4. ¿PASS? → Activar y documentar
5. ¿FAIL? → Corregir según reporte → Volver a paso 2
```

Este ciclo asegura que ningún bot se active sin haber pasado las validaciones de calidad.
