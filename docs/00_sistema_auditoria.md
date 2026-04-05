# Sistema de Auditoría Kommo CRM - Documento Maestro

## ¿Qué es este sistema?

Es un framework completo para **auditar, documentar, implementar y mantener** automatizaciones en Kommo CRM. Funciona en 5 fases que se construyen una sobre otra, donde cada fase produce entregables concretos y alimenta a la siguiente.

El objetivo final es que, con todo documentado y estructurado, cualquier persona pueda:
1. Entender exactamente cómo funciona el CRM del cliente
2. Seguir una guía paso a paso para crear o mejorar bots
3. Validar automáticamente que un bot está bien construido
4. Reportar un error o solicitar algo nuevo y recibir un documento detallado para resolverlo

---

## Flujo Completo del Sistema

```mermaid
flowchart TD
    START([🟢 Inicio]) --> F1

    subgraph F1["FASE 1: Extracción de Datos"]
        F1A[Cliente da accesos] --> F1B[API: GET pipelines + etapas]
        F1B --> F1C[API: GET campos personalizados]
        F1C --> F1D[Cliente exporta JSON bots]
        F1D --> F1E[Cliente da capturas activadores]
        F1E --> F1F[Todo se guarda en PostgreSQL]
    end

    F1 --> F2

    subgraph F2["FASE 2: Documentación del Estado Actual"]
        F2A[Generar diagramas Mermaid por bot] --> F2B[Documentar etapas y pipelines]
        F2B --> F2C[Documentar campos y su uso]
        F2C --> F2D[Documentar activadores y etiquetas]
        F2D --> F2E[Detectar errores críticos]
        F2E --> F2F["📄 PDF: Así funciona tu CRM"]
    end

    F2 --> F3

    subgraph F3["FASE 3: Plan de Acción + Guía de Bots"]
        F3A[Proponer mejoras priorizadas] --> F3B[Guía paso a paso por cada bot]
        F3B --> F3C[Especificar campos y etapas nuevas]
        F3C --> F3D[Especificar plantillas WhatsApp]
        F3D --> F3E[Instrucciones de creación desde API]
        F3E --> F3F["📄 PDF: Guía de Implementación"]
    end

    F3 --> F4

    subgraph F4["FASE 4: Validación de Flujos"]
        F4A[Cliente crea bot siguiendo guía] --> F4B[Cliente sube JSON del bot creado]
        F4B --> F4C[Sistema valida automáticamente]
        F4C --> F4D{¿Pasó validación?}
        F4D -->|Sí ✅| F4E[Bot aprobado y documentado]
        F4D -->|No ❌| F4F[Reporte de errores + correcciones]
        F4F --> F4A
    end

    F4 --> F5

    subgraph F5["FASE 5: Soporte Continuo"]
        F5A["Alguien reporta error 🐛"] --> F5B[Sistema genera doc de solución]
        F5C["Alguien solicita algo nuevo 💡"] --> F5D[Sistema genera doc de implementación]
        F5B --> F5E[Ejecutar solución siguiendo doc]
        F5D --> F5E
        F5E --> F4B
    end
```

---

## Detalle por Fase

### FASE 1: Extracción de Datos

**¿Qué necesitamos del cliente?**

| # | Dato | Cómo se obtiene | Para qué sirve |
|---|------|-----------------|-----------------|
| 1 | URL del CRM | Cliente la da | Conectar a la API |
| 2 | Token API | Long-lived token o OAuth (ver `credentials/README.md`) | Autenticar requests |
| 3 | JSON de bots activos | Exportar desde Kommo Salesbot | Analizar flujos |
| 4 | Capturas de activadores | Screenshots de los triggers | Documentar qué dispara cada bot |
| 5 | Planes de WhatsApp | Cliente nos informa | Saber qué plantillas y tier tiene |
| 6 | Planes futuros | Reunión con cliente | Diseñar mejoras alineadas |

**¿Qué extraemos por API?**

```bash
# Extraer todo y guardar en PostgreSQL
python scripts/kommo_api.py --all --db

# Esto ejecuta:
# GET /api/v4/leads/pipelines → pipelines + etapas
# GET /api/v4/leads/custom_fields → campos de leads
# GET /api/v4/contacts/custom_fields → campos de contactos
# GET /api/v4/companies/custom_fields → campos de empresas
```

**¿Dónde queda todo?**
- JSON crudos en `data/` (archivos)
- Datos estructurados en **PostgreSQL** (para consultas y análisis)

---

### FASE 2: Documentación del Funcionamiento Actual

**Objetivo:** Crear un documento PDF claro donde el cliente entienda exactamente cómo funciona su CRM automatizado.

**El documento incluye:**

1. **Mapa de Pipelines**
   - Cada pipeline con sus etapas ordenadas
   - Diagrama visual del flujo de un lead por el pipeline
   - Qué bots operan en cada transición

2. **Flujo de Cada Bot (Diagrama Mermaid)**
   - Nodo por nodo: qué hace y en qué orden
   - Mensajes que envía (con las variables resueltas)
   - Condiciones y bifurcaciones
   - Esperas y temporizadores
   - Qué otros bots llama

3. **Activadores y Etiquetas**
   - Qué evento dispara cada bot
   - Condiciones/filtros del trigger
   - Etiquetas que se agregan/remueven y su significado

4. **Campos Personalizados**
   - Inventario completo (leads, contactos, empresas)
   - Cuáles usa cada bot y para qué
   - Cuáles no usa ningún bot (candidatos a limpiar)

5. **Errores Críticos Detectados**
   - Bots que no se detienen antes de iniciar otro
   - Mensajes sin manejo de error
   - Esperas sin timeout
   - Campos/etapas que no existen
   - Plantillas de WhatsApp faltantes

```bash
# Generar análisis automático
python scripts/analizar.py --all

# Generar PDF
python scripts/generar_pdf.py --cliente "Empresa X"
```

**Entregable:** `informe_auditoria.pdf`

---

### FASE 3: Plan de Acción + Guía de Creación de Bots

**Objetivo:** Dar al cliente (o al equipo técnico) una guía clara de qué hacer y cómo hacerlo.

**El plan incluye:**

#### A. Mejoras Priorizadas
Cada mejora con:
- Descripción clara del problema y la solución
- Impacto (alto/medio/bajo) vs Esfuerzo (alto/medio/bajo)
- Prioridad resultante (P1 a P4)

#### B. Guía Paso a Paso por Cada Bot a Crear/Modificar

Para cada bot se detalla:

```
📋 BOT: [Nombre del Bot]
━━━━━━━━━━━━━━━━━━━━━━━━
📌 Propósito: [Qué problema resuelve]
🎯 Activador: [Qué lo dispara]
📊 Pipeline: [En qué pipeline opera]

🔧 PASO 1: Crear campos personalizados necesarios
   → Campo "X" tipo select en leads (si no existe)
   → Se puede crear vía API: POST /api/v4/leads/custom_fields

🔧 PASO 2: Crear etapas necesarias
   → Etapa "Y" en pipeline Z (si no existe)
   → Se puede crear vía API: POST /api/v4/leads/pipelines/{id}/statuses

🔧 PASO 3: Crear plantillas de WhatsApp necesarias
   → Plantilla: "Seguimiento {{1}}"
   → Categoría: Utility
   → Tiempo de aprobación: 1-48h

🔧 PASO 4: Construir el bot en Kommo Salesbot
   [Diagrama Mermaid del flujo]

   Nodo 1: Enviar mensaje → "Hola {{contact.name}}..."
   Nodo 2: Esperar respuesta (timeout: 60 min)
   Nodo 3: Si responde → mover a etapa "Contactado"
   Nodo 4: Si no responde → enviar plantilla de seguimiento
   Nodo 5: Agregar etiqueta "bot_seguimiento_activo"
   Nodo 6: FIN (IMPORTANTE: detener antes de iniciar otro bot)

🔧 PASO 5: Configurar el activador
   → Trigger: Lead entra a etapa "Nuevo"
   → Pipeline: "Ventas Principal"
   → Condición: No tiene etiqueta "bot_seguimiento_activo"

🔧 PASO 6: Probar y exportar JSON para validación
```

#### C. Referencia de Herramientas
- Todas las acciones disponibles del Salesbot (ver `docs/referencia_acciones_bot.md`)
- Reglas de WhatsApp (ver `docs/reglas_whatsapp.md`)
- Variables disponibles
- Cómo crear campos y etapas desde terminal

**Entregable:** `docs/02_plan_accion_guia_bots.md` → incluido en el PDF

---

### FASE 4: Validación de Flujos

**Objetivo:** Cuando el cliente crea un bot siguiendo la guía, lo exporta como JSON y nosotros validamos automáticamente que está bien.

**Proceso:**
```
Cliente crea bot → Exporta JSON → Sube a data/bots/nuevo_bot.json
                                          ↓
                              python scripts/validar_bot.py nuevo_bot.json
                                          ↓
                              ┌─── VALIDACIONES ────┐
                              │ ✅ Estructura JSON    │
                              │ ✅ Handlers válidos   │
                              │ ✅ Campos existen     │
                              │ ✅ Etapas existen     │
                              │ ✅ Bot se detiene     │
                              │ ✅ Errores manejados  │
                              │ ✅ Timeouts en waits  │
                              │ ✅ WhatsApp: plantillas│
                              └──────────────────────┘
                                          ↓
                              Reporte: PASS ✅ o FAIL ❌
                              (con detalles de qué corregir)
```

**Reglas de validación:**
1. El JSON tiene estructura válida de Salesbot
2. Todos los handlers son reconocidos
3. Los campos personalizados referenciados existen en la DB
4. Las etapas referenciadas existen en la DB
5. Si el bot inicia otro, se detiene después (`_stop`)
6. Todos los `send_message` tienen `on_error`
7. Los `waits` de tipo mensaje tienen timer de respaldo
8. Si hay mensajes fuera de 24h, se usan plantillas
9. No hay bucles infinitos detectables
10. Las etiquetas de control están presentes

**Entregable:** Reporte en `data/validaciones/`

---

### FASE 5: Sistema de Soporte Continuo

**Objetivo:** Con todo el CRM documentado, estructurado en PostgreSQL, y las reglas mapeadas, el sistema puede generar documentos de solución automáticamente.

#### ¿Cómo funciona?

**Caso 1: Error reportado**
```bash
python scripts/generar_solucion.py \
  --tipo error \
  --descripcion "El bot de seguimiento envía mensajes duplicados al lead"
```

El sistema:
1. Busca en la DB qué bots están relacionados con "seguimiento"
2. Analiza los pasos del bot buscando patrones de error comunes
3. Cruza con las reglas de validación
4. Genera un documento con:
   - **Diagnóstico probable** (basado en errores conocidos)
   - **Pasos para confirmar** el error
   - **Solución paso a paso** con los nodos exactos a modificar
   - **Validación post-corrección**

**Caso 2: Nueva solicitud**
```bash
python scripts/generar_solucion.py \
  --tipo solicitud \
  --descripcion "Crear bot de reactivación para leads que no responden en 7 días"
```

El sistema:
1. Identifica los pipelines y etapas relevantes de la DB
2. Identifica los campos personalizados disponibles
3. Verifica qué plantillas de WhatsApp serían necesarias
4. Genera un documento con:
   - **Diagrama Mermaid** del flujo propuesto
   - **Pasos de implementación** detallados
   - **Campos/etapas nuevas** necesarias (con comandos API)
   - **Plantillas WhatsApp** a crear
   - **Checklist de validación** post-implementación

#### Base de conocimiento

El sistema funciona porque tiene:
- 📊 **PostgreSQL** con todos los datos del CRM (pipelines, campos, bots, pasos)
- 📋 **Reglas de validación** que conocen errores comunes
- 📖 **Referencia de acciones** del Salesbot
- 📱 **Reglas de WhatsApp** (24h, plantillas, tiers)
- 🔍 **Historial** de errores resueltos y solicitudes implementadas

Cada solución generada se guarda en `soluciones/errores/` o `soluciones/solicitudes/` y alimenta la base de conocimiento para futuras consultas.

---

## Resumen de Entregables

| Fase | Entregable | Formato | Destinatario |
|------|-----------|---------|--------------|
| 1 | Datos del CRM | PostgreSQL + JSON | Sistema interno |
| 2 | Informe de auditoría | PDF | Cliente |
| 3 | Guía de implementación | PDF + MD | Equipo técnico |
| 4 | Reportes de validación | MD | Equipo técnico |
| 5 | Documentos de solución | MD | Quien reportó |

---

## Resumen de Scripts

| Script | Fase | Qué hace |
|--------|------|----------|
| `kommo_api.py --validate` | 1 | Valida token y permisos |
| `kommo_api.py --all --db` | 1 | Extrae pipelines, campos → DB |
| `kommo_api.py --load-bots` | 1 | Carga JSON de bots → DB |
| `analizar.py --all` | 2 | Genera estructura, diagramas, errores |
| `generar_pdf.py` | 2-3 | PDF profesional del informe |
| `validar_bot.py` | 4 | Valida bot contra reglas y DB |
| `generar_solucion.py` | 5 | Genera doc de solución/implementación |
