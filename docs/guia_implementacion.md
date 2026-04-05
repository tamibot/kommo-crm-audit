# Guía de Implementación - Paso a Paso

## Visión General

Esta guía detalla el proceso completo desde la recolección de datos hasta la entrega del informe de auditoría con plan de acción.

---

## PASO 1: Preparación del Entorno

### 1.1 Requisitos del sistema
```bash
# Python 3.10+
python3 --version

# PostgreSQL 14+
psql --version

# Dependencias Python
pip install requests python-dotenv psycopg2-binary markdown weasyprint
```

### 1.2 Crear la base de datos
```bash
# Opción A: PostgreSQL local
createdb kommo_audit
psql kommo_audit < scripts/schema.sql

# Opción B: Docker
docker run -d --name kommo_db -e POSTGRES_DB=kommo_audit \
  -e POSTGRES_USER=auditor -e POSTGRES_PASSWORD=audit_pass \
  -p 5432:5432 postgres:16
```

### 1.3 Configurar credenciales
```bash
cp credentials/.env.example credentials/.env
# Editar credentials/.env con los datos del cliente
```

---

## PASO 2: Obtener Accesos del Cliente

### Checklist de información necesaria

| # | Dato | Estado | Notas |
|---|------|--------|-------|
| 1 | URL del CRM (`https://X.kommo.com`) | ⬜ | |
| 2 | Email de admin | ⬜ | |
| 3 | Contraseña o token API | ⬜ | |
| 4 | Client ID de integración | ⬜ | |
| 5 | Client Secret | ⬜ | |
| 6 | Código de autorización | ⬜ | |
| 7 | JSON de bots (todos los activos) | ⬜ | Ver instrucciones abajo |
| 8 | Capturas de activadores | ⬜ | Ver instrucciones abajo |
| 9 | Info de planes WhatsApp | ⬜ | Proveedor WABA, tier actual |
| 10 | Planes futuros del cliente | ⬜ | Qué quieren lograr |

### Instrucciones para el cliente: Exportar bots

**Opción A: Desde la interfaz de Kommo**
1. Ir a **Configuración > Comunicaciones > Salesbot**
2. Para cada bot activo:
   a. Abrir el bot haciendo clic en su nombre
   b. Clic en el menú **⋮** (tres puntos) arriba a la derecha
   c. Seleccionar **"Exportar"**
   d. Guardar el JSON con un nombre descriptivo
3. Repetir para cada bot

**Opción B: Vía DevTools del navegador**
1. Abrir el bot en Kommo
2. Presionar **F12** para abrir DevTools
3. Ir a la pestaña **Network**
4. Recargar la página
5. Buscar el request que contiene el JSON del bot
6. Clic derecho → **Copy response**
7. Guardar en un archivo .json

**Opción C: Capturas de activadores**
1. Ir a **Configuración > Comunicaciones > Salesbot**
2. Para cada bot, hacer clic en **"Condiciones de lanzamiento"** (o "Trigger")
3. Tomar captura de pantalla completa mostrando:
   - Nombre del bot
   - Tipo de trigger (nuevo lead, cambio de etapa, etc.)
   - Condiciones/filtros del trigger
   - Pipeline y etapa asociados (si aplica)
4. Guardar como `bot_NOMBRE_trigger.png`

---

## PASO 3: Validar Conexión y Extraer Datos

### 3.1 Validar token
```bash
python scripts/kommo_api.py --validate
```

Resultado esperado:
```
✅ Conexión exitosa a miempresa.kommo.com
✅ Token válido (expira en 23h 45m)
✅ Permisos: leads ✓, contacts ✓, companies ✓, pipelines ✓
✅ Cuenta: Mi Empresa (Plan: Enterprise)
```

### 3.2 Extraer pipelines y campos
```bash
python scripts/kommo_api.py --all --db
```

Esto ejecuta:
1. `GET /api/v4/leads/pipelines` → Guarda en DB + `data/pipelines/`
2. `GET /api/v4/leads/custom_fields` → Guarda en DB + `data/custom_fields/`
3. `GET /api/v4/contacts/custom_fields` → Guarda en DB + `data/custom_fields/`
4. `GET /api/v4/companies/custom_fields` → Guarda en DB + `data/custom_fields/`

### 3.3 Cargar bots en la base de datos
```bash
python scripts/kommo_api.py --load-bots data/bots/
```

---

## PASO 4: Análisis Inicial

### 4.1 Generar reporte de estructura
```bash
python scripts/analizar.py --estructura
```

Produce:
- Resumen de pipelines y etapas
- Inventario de campos personalizados
- Lista de bots con sus características
- Mapa de relaciones bot-a-bot

### 4.2 Generar diagramas Mermaid por bot
```bash
python scripts/analizar.py --diagramas
```

Para cada bot genera un diagrama como:
```mermaid
flowchart TD
    START([🟢 Inicio]) --> N0["📨 Enviar mensaje<br/>Canal: WhatsApp"]
    N0 --> N1{"⏳ Esperar<br/>Mensaje recibido"}
    N1 -->|Respuesta| N2{"⏱️ Timer<br/>60 segundos"}
    N2 --> N3["🔄 Cambiar etapa<br/>Pipeline: Ventas<br/>Etapa: Contactado"]
    N3 --> N4["📝 Establecer campo<br/>lead.cf.1248115 = ..."]
    N4 --> N5{"🔀 Round Robin"}
    N5 -->|Variante A| N6["🤖 Iniciar Bot #59965"]
    N5 -->|Variante B| FIN1([🔴 Fin])
    N6 --> FIN2([🔴 Fin])
```

### 4.3 Cruzar datos con tablas de PostgreSQL
```sql
-- ¿Qué campos personalizados NO usa ningún bot?
SELECT cf.name, cf.entity_type, cf.field_type
FROM custom_fields cf
WHERE cf.id NOT IN (
    SELECT DISTINCT (jsonb_extract_path_text(bs.params, 'params', 'custom_field'))::text
    FROM bot_steps bs
    WHERE bs.action_name = 'set_custom_fields'
)
ORDER BY cf.entity_type, cf.name;

-- ¿Qué etapas NO tienen ningún bot que mueva leads ahí?
SELECT p.name AS pipeline, ps.name AS etapa
FROM pipeline_statuses ps
JOIN pipelines p ON p.id = ps.pipeline_id
WHERE ps.id NOT IN (
    SELECT DISTINCT (bs.params->'params'->>'value')::bigint
    FROM bot_steps bs
    WHERE bs.action_name = 'change_status'
)
ORDER BY p.name, ps.sort;
```

---

## PASO 5: Documentación Detallada

### 5.1 Completar `docs/flujo_bots.md`
Para cada bot, llenar:
- Diagrama Mermaid (generado automáticamente)
- Tabla de pasos con descripciones claras
- Variables utilizadas (resueltas con nombres de campos reales)
- Integraciones detectadas
- Observaciones y problemas

### 5.2 Completar `docs/activadores.md`
Con las capturas del cliente:
- Documentar cada activador
- Cruzar con los pipelines/etapas de la DB
- Identificar conflictos entre activadores

### 5.3 Completar `docs/etapas_pipeline.md`
Con los datos de la API:
- Tabla de cada pipeline con sus etapas
- Diagrama de flujo del pipeline
- Bots asociados a cada transición

### 5.4 Completar `docs/campos_personalizados.md`
Con los datos de la API:
- Inventario completo
- Campos usados vs no usados
- Campos que podrían consolidarse

---

## PASO 6: Identificar Mejoras y Errores

### 6.1 Ejecutar análisis automático
```bash
python scripts/analizar.py --errores
```

Detecta automáticamente:
- Bots sin `_stop` después de `start` (otro bot)
- Nodos `send_message` sin `on_error`
- Waits sin timeout de respaldo
- Campos referenciados que no existen
- Etapas referenciadas que no existen
- Posibles bucles infinitos

### 6.2 Análisis manual
Revisar cada bot buscando:
- Lógica de negocio incorrecta
- Mensajes con variables vacías
- Falta de seguimiento en rutas alternativas
- Oportunidades de personalización

---

## PASO 7: Crear Plan de Acción

### Estructura del plan

**Fase 1 - Quick Wins (Semana 1-2):**
Mejoras inmediatas sin riesgo:
- Agregar manejo de errores
- Agregar etiquetas de control
- Corregir campos/etapas incorrectos

**Fase 2 - Optimización (Semana 3-4):**
Mejoras en bots existentes:
- Consolidar bots redundantes
- Mejorar lógica de condiciones
- Implementar lógica de ventana 24h

**Fase 3 - Nuevos Bots (Semana 5-8):**
Creación de nuevos bots:
- Bot de seguimiento automatizado
- Bot de reactivación de leads fríos
- Bot de onboarding de nuevos clientes

### Para cada nuevo bot propuesto, incluir:
1. **Nombre y propósito** del bot
2. **Activador** (qué lo dispara)
3. **Diagrama Mermaid** del flujo propuesto
4. **Pasos detallados** con mensajes y acciones
5. **Campos personalizados necesarios** (existentes o nuevos)
6. **Nuevas etapas necesarias** (si aplica)
7. **Plantillas de WhatsApp necesarias** (si aplica)
8. **Estimación de tiempo** de implementación

---

## PASO 8: Generar PDF del Informe

```bash
python scripts/generar_pdf.py --output informe_auditoria.pdf
```

El PDF incluye:
1. Portada profesional
2. Índice con hipervínculos
3. Todos los documentos de `docs/` combinados
4. Diagramas Mermaid renderizados como imágenes
5. Tablas formateadas
6. Pie de página con numeración

---

## PASO 9: Presentación al Cliente

### Preparar la sesión
1. Compartir PDF 24h antes de la reunión
2. Preparar presentación resumida (10-15 min)
3. Tener acceso al CRM para demos en vivo

### Agenda sugerida
1. **Resumen ejecutivo** (5 min)
2. **Estado actual** - flujos y bots (10 min)
3. **Errores críticos** encontrados (10 min)
4. **Propuestas de mejora** (15 min)
5. **Plan de acción** (10 min)
6. **Q&A** (10 min)

---

## Notas sobre Creación desde Terminal

### Crear campos personalizados vía API
```bash
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/custom_fields \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '[{
    "name": "Bot Activo",
    "type": "select",
    "enums": [
      {"value": "Ninguno", "sort": 1},
      {"value": "Bot Seguimiento", "sort": 2},
      {"value": "Bot Reactivación", "sort": 3}
    ]
  }]'
```

### Crear nuevas etapas vía API
```bash
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/pipelines/PIPELINE_ID/statuses \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '[{
    "name": "En Seguimiento Automático",
    "sort": 3,
    "color": "#ffcc00"
  }]'
```

> **NOTA:** Los colores de las etapas son **predefinidos por Kommo**. Consultar la referencia de colores disponibles en la API.
> Se pueden agregar hasta **3 descripciones por etapa** (niveles: newbie, candidate, master), máximo 1000 caracteres cada una.

### Crear pipelines completos vía API
```bash
curl -X POST https://SUBDOMINIO.kommo.com/api/v4/leads/pipelines \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '[{
    "name": "Pipeline Automatizado",
    "sort": 2
  }]'
```

> **VENTAJA:** Crear campos, etapas y pipelines desde la terminal permite automatizar la configuración y documentar exactamente qué se creó, evitando errores manuales. Requiere usuario con rol de **administrador**.

---

## Apéndice: Guía de Bots de Seguimiento

### ¿Qué es un bot de seguimiento?
Un bot que contacta automáticamente a leads que no han respondido después de un tiempo determinado.

### Estructura típica:
```mermaid
flowchart TD
    START([Inicio]) --> CHECK{"¿Respondió<br/>en 24h?"}
    CHECK -->|Sí| TAG1["Agregar tag:<br/>respondió"]
    CHECK -->|No| MSG1["Enviar recordatorio<br/>(Plantilla WhatsApp)"]
    MSG1 --> WAIT2{"¿Respondió<br/>en 48h?"}
    WAIT2 -->|Sí| TAG2["Agregar tag:<br/>respondió_tardío"]
    WAIT2 -->|No| MSG2["Segundo recordatorio"]
    MSG2 --> WAIT3{"¿Respondió<br/>en 72h?"}
    WAIT3 -->|Sí| TAG3["Mover a:<br/>Contactado"]
    WAIT3 -->|No| COLD["Mover a:<br/>Lead Frío"]
    TAG1 --> FIN([Fin])
    TAG2 --> FIN
    TAG3 --> FIN
    COLD --> FIN
```

### Consideraciones clave:
1. **Siempre usar plantillas** después de 24h sin respuesta
2. **No enviar más de 3 intentos** para no ser marcado como spam
3. **Espaciar los intentos** (24h → 48h → 72h)
4. **Marcar con etiquetas** para saber el estado del seguimiento
5. **Mover a "Lead Frío"** si no responde nunca
