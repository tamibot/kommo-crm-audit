# Fase 5: Sistema de Soporte Continuo

## Propósito
Con todo el CRM documentado, los datos en PostgreSQL, y las reglas mapeadas, este sistema permite que cualquier persona reporte un error o solicite una nueva funcionalidad y reciba un **documento detallado** para resolverlo o implementarlo.

Es el componente que convierte una auditoría puntual en un **sistema de soporte continuo**.

---

## ¿Cómo funciona?

```mermaid
flowchart TD
    INPUT["📝 Alguien describe un error o solicitud"]
    INPUT --> CLASSIFY{"¿Qué tipo es?"}

    CLASSIFY -->|🐛 Error| ERROR_FLOW
    CLASSIFY -->|💡 Solicitud| REQUEST_FLOW

    subgraph ERROR_FLOW["Flujo de Error"]
        E1["Buscar bots relacionados en DB"]
        E1 --> E2["Analizar pasos del bot"]
        E2 --> E3["Cruzar con errores conocidos"]
        E3 --> E4["Generar diagnóstico"]
        E4 --> E5["Generar pasos de solución"]
    end

    subgraph REQUEST_FLOW["Flujo de Solicitud"]
        R1["Identificar pipelines/etapas relevantes"]
        R1 --> R2["Identificar campos disponibles"]
        R2 --> R3["Verificar plantillas necesarias"]
        R3 --> R4["Diseñar flujo del bot"]
        R4 --> R5["Generar guía de implementación"]
    end

    ERROR_FLOW --> DOC["📄 Documento de Solución"]
    REQUEST_FLOW --> DOC2["📄 Documento de Implementación"]

    DOC --> SAVE["Guardar en soluciones/"]
    DOC2 --> SAVE
    SAVE --> KB["Alimenta base de conocimiento"]
```

---

## Uso

### Reportar un Error
```bash
python scripts/generar_solucion.py \
  --tipo error \
  --descripcion "El bot de seguimiento envía mensajes duplicados al lead"
```

### Solicitar Nueva Funcionalidad
```bash
python scripts/generar_solucion.py \
  --tipo solicitud \
  --descripcion "Crear bot de reactivación para leads que no responden en 7 días"
```

---

## Formato del Documento de Solución (Error)

```markdown
# Solución: [Título del error]
Fecha: YYYY-MM-DD
Reportado por: [Quien reportó]

## Descripción del Error
[Descripción original del error]

## Diagnóstico

### Bots Relacionados
| Bot | Relevancia | Razón |
|-----|-----------|-------|
| [Bot X] | Alta | Contiene lógica de seguimiento |
| [Bot Y] | Media | Inicia Bot X |

### Causa Probable
[Explicación basada en el análisis de los pasos del bot y errores conocidos]

Patrón detectado: [Nombre del patrón de error]
- Bot inicia otro sin detenerse → mensajes duplicados
- O: Dos bots con triggers similares se ejecutan simultáneamente
- O: Bot no tiene etiqueta de control y se re-ejecuta

### Evidencia
```sql
-- Query que muestra el problema
SELECT b.name, bs.step_number, bs.handler, bs.params
FROM bot_steps bs JOIN bots b ON b.id = bs.bot_id
WHERE b.name LIKE '%seguimiento%'
ORDER BY b.name, bs.step_number;
```

## Solución Paso a Paso

### Paso 1: [Acción]
[Instrucción detallada]

### Paso 2: [Acción]
[Instrucción detallada]

### Paso 3: Validar la corrección
```bash
python scripts/validar_bot.py data/bots/bot_corregido.json --db
```

## Verificación Post-Corrección
- [ ] Bot exportado y validado sin errores
- [ ] Probado con lead de prueba
- [ ] Sin mensajes duplicados en 24h de observación
- [ ] Documentado en la base de datos
```

---

## Formato del Documento de Implementación (Solicitud)

```markdown
# Implementación: [Título de la solicitud]
Fecha: YYYY-MM-DD
Solicitado por: [Quien solicitó]

## Descripción de la Solicitud
[Descripción original]

## Análisis de Viabilidad

### Recursos Disponibles
| Recurso | Estado | Notas |
|---------|--------|-------|
| Pipeline "Ventas" | ✅ Existe | Tiene 5 etapas |
| Campo "Estado Bot" | ❌ No existe | Crear tipo select |
| Plantilla "Seguimiento" | ❌ No existe | Crear categoría Utility |

### Impacto en Bots Existentes
[Análisis de si el nuevo bot afecta a los existentes]

## Diseño del Bot

### Diagrama de Flujo
```mermaid
flowchart TD
    START([🟢 Inicio]) --> ... --> FIN([🔴 Fin])
```

### Tabla de Pasos
| Paso | Acción | Detalle |
|------|--------|---------|
| 0 | ... | ... |

## Guía de Implementación

### Paso 1: Crear campos necesarios
```bash
curl -X POST ...
```

### Paso 2: Crear etapas necesarias
```bash
curl -X POST ...
```

### Paso 3: Crear plantillas de WhatsApp
[Instrucciones para crear y esperar aprobación]

### Paso 4: Construir el bot en Kommo
[Instrucciones nodo por nodo]

### Paso 5: Configurar activador
[Tipo de trigger y condiciones]

### Paso 6: Exportar y validar
```bash
python scripts/validar_bot.py data/bots/nuevo_bot.json --db
```

## Estimación
- Tiempo de implementación: [X horas]
- Tiempo de aprobación de plantillas: [1-48h]
- Tiempo de pruebas: [X horas]

## Checklist Post-Implementación
- [ ] Campos creados
- [ ] Etapas creadas
- [ ] Plantillas aprobadas
- [ ] Bot construido
- [ ] Bot validado
- [ ] Bot activado
- [ ] Probado con lead real
- [ ] Documentado en DB
```

---

## Base de Conocimiento

### Errores Conocidos y Sus Soluciones

| Patrón | Síntoma | Causa | Solución |
|--------|---------|-------|----------|
| `duplicate_messages` | Lead recibe mensaje 2+ veces | Bot inicia otro sin detenerse | Agregar `_stop` después de `start` |
| `bot_stuck` | Bot no avanza | `wait` sin timer de respaldo | Agregar condición de timer |
| `message_not_sent` | Mensaje no se entrega | Fuera de ventana 24h sin plantilla | Usar plantilla aprobada |
| `field_not_found` | Error en set_custom_fields | Campo eliminado o ID incorrecto | Verificar ID en DB, recrear campo |
| `stage_not_found` | Error en change_status | Etapa eliminada o ID incorrecto | Verificar ID en DB, recrear etapa |
| `double_bot` | Dos bots activos simultáneamente | Sin etiqueta de control | Agregar check de etiqueta al inicio |
| `infinite_loop` | Bot se ejecuta infinitamente | Bot A → Bot B → Bot A | Agregar condición de salida |
| `spam_warning` | Cuenta con calidad amarilla/roja | Demasiados mensajes sin respuesta | Reducir intentos, espaciar envíos |

### Donde se almacena todo
```
soluciones/
├── errores/
│   ├── 2024-01-15_mensajes_duplicados_bot_seguimiento.md
│   ├── 2024-01-20_bot_colgado_sin_respuesta.md
│   └── ...
└── solicitudes/
    ├── 2024-02-01_bot_reactivacion_leads_frios.md
    ├── 2024-02-10_bot_onboarding_clientes.md
    └── ...
```

Cada documento resuelto alimenta la base de conocimiento y mejora las soluciones futuras.

---

## Integración con LLMs

Este sistema está diseñado para que una LLM (como Claude) pueda:

1. **Leer** toda la documentación del proyecto (`CLAUDE.md`, `llms.txt`, `docs/`)
2. **Consultar** la base de datos PostgreSQL con los datos del CRM
3. **Analizar** los JSON de bots existentes
4. **Generar** documentos de solución o implementación
5. **Validar** bots nuevos contra las reglas

El flujo ideal es:
```
Usuario describe problema/solicitud
    ↓
LLM lee contexto (CLAUDE.md + docs/ + DB)
    ↓
LLM genera documento detallado
    ↓
Equipo técnico ejecuta las instrucciones
    ↓
Bot se valida automáticamente
    ↓
Documento se guarda como referencia futura
```
