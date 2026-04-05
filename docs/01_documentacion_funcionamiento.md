# Fase 2: Documentación del Funcionamiento Actual

## Propósito
Este documento es el **template** para generar la documentación completa de cómo funciona el CRM del cliente. Se completa automáticamente con los datos extraídos en la Fase 1 y se complementa manualmente con las capturas de activadores.

El resultado final se exporta como **PDF profesional** para entregar al cliente.

---

## 1. Resumen Ejecutivo

> _Se completa después del análisis._

- **Cliente:** [Nombre]
- **Fecha de auditoría:** [Fecha]
- **Subdominio Kommo:** [subdominio.kommo.com]
- **Pipelines encontrados:** [X]
- **Campos personalizados:** [X leads / X contactos / X empresas]
- **Bots activos:** [X]
- **Errores críticos detectados:** [X]

---

## 2. Arquitectura del CRM

### 2.1 Mapa General de Pipelines

> _Generado automáticamente por `analizar.py --estructura`_

```mermaid
flowchart LR
    subgraph P1["Pipeline: [Nombre]"]
        E1["[Etapa 1]"] --> E2["[Etapa 2]"] --> E3["[Etapa 3]"]
        E3 --> WIN["✅ Ganado"]
        E3 --> LOST["❌ Perdido"]
    end
```

### 2.2 Tabla de Pipelines y Etapas

| Pipeline | Etapa | Orden | ID | Bot asociado |
|----------|-------|-------|----|-------------|
| _Auto_ | _Auto_ | _Auto_ | _Auto_ | _Manual_ |

---

## 3. Flujo de Cada Bot

> _Generado automáticamente por `analizar.py --diagramas`_

### Bot: [Nombre del Bot]

**Información general:**
| Campo | Valor |
|-------|-------|
| Nombre | [Nombre] |
| Estado | Activo / Inactivo |
| Pipeline | [Nombre del pipeline] |
| Activador | [Tipo de trigger] |
| Pasos | [Cantidad] |
| Usa WhatsApp | Sí / No |
| Llama otros bots | Sí / No |

**Diagrama de flujo:**
```mermaid
flowchart TD
    START([🟢 Inicio]) --> N0["📨 Enviar mensaje"]
    N0 --> N1{"⏳ Esperar respuesta"}
    N1 --> N2["⚡ Acción"]
    N2 --> FIN([🔴 Fin])
```

**Tabla de pasos:**
| Paso | Handler | Detalle | Siguiente |
|------|---------|---------|-----------|
| 0 | send_message | "Texto del mensaje..." | 1 |
| 1 | waits | Esperar: mensaje recibido | 2 |
| ... | ... | ... | ... |

**Variables utilizadas:**
| Variable | Campo real | Entidad |
|----------|-----------|---------|
| `{{contact.name}}` | Nombre | Contacto |
| `{{lead.cf.XXXXX}}` | [Nombre del campo] | Lead |

**Observaciones:**
- [Errores detectados]
- [Mejoras sugeridas]

---

## 4. Activadores y Etiquetas

### 4.1 Tabla de Activadores
| Bot | Tipo de Trigger | Condición | Pipeline | Etapa | Captura |
|-----|----------------|-----------|----------|-------|---------|
| _Manual_ | _Manual_ | _Manual_ | _Manual_ | _Manual_ | _Sí/No_ |

### 4.2 Tipos de activadores encontrados
- **Nuevo lead:** Se dispara al crear un lead en un pipeline
- **Cambio de etapa:** Se dispara cuando un lead se mueve de etapa
- **Mensaje entrante:** Se dispara al recibir un mensaje del contacto
- **Campo modificado:** Se dispara al cambiar un campo específico

### 4.3 Etiquetas en uso
| Etiqueta | Usada por bot | Acción | Propósito |
|----------|--------------|--------|-----------|
| _Auto_ | _Auto_ | Agregar/Remover | _Manual_ |

---

## 5. Campos Personalizados

### 5.1 Campos de Leads
| Nombre | Tipo | ID | Obligatorio | Usado por bots | Opciones |
|--------|------|----|-------------|----------------|----------|
| _Auto_ | _Auto_ | _Auto_ | _Auto_ | _Auto_ | _Auto_ |

### 5.2 Campos de Contactos
| Nombre | Tipo | ID | Obligatorio | Usado por bots | Opciones |
|--------|------|----|-------------|----------------|----------|
| _Auto_ | _Auto_ | _Auto_ | _Auto_ | _Auto_ | _Auto_ |

### 5.3 Campos de Empresas
| Nombre | Tipo | ID | Obligatorio | Usado por bots | Opciones |
|--------|------|----|-------------|----------------|----------|
| _Auto_ | _Auto_ | _Auto_ | _Auto_ | _Auto_ | _Auto_ |

### 5.4 Campos sin uso
> Campos personalizados que ningún bot referencia. Candidatos a limpiar o a integrar.

| Nombre | Tipo | Entidad | Recomendación |
|--------|------|---------|---------------|
| _Auto_ | _Auto_ | _Auto_ | _Manual_ |

---

## 6. Errores Críticos Detectados

> _Generado automáticamente por `analizar.py --errores`_

| # | Bot | Tipo | Severidad | Descripción | Impacto |
|---|-----|------|-----------|-------------|---------|
| 1 | _Auto_ | _Auto_ | CRÍTICO/ALTO/MEDIO | _Auto_ | _Manual_ |

### Tipos de errores que se detectan automáticamente:
- 🔴 **CRÍTICO:** Bot inicia otro sin detenerse → mensajes duplicados
- 🔴 **CRÍTICO:** Referencias a campos/etapas que no existen
- 🟡 **ALTO:** send_message sin manejo de error (on_error)
- 🟡 **ALTO:** wait sin timer de respaldo → bot colgado indefinidamente
- 🟠 **MEDIO:** Posibles envíos fuera de ventana 24h sin plantilla
- 🔵 **BAJO:** Campos no utilizados, etapas vacías

---

## 7. Mapa de Relaciones entre Bots

```mermaid
graph LR
    Bot_A -->|inicia| Bot_B
    Bot_A -->|inicia| Bot_C
    Bot_B -->|mueve lead| Etapa_X
    Bot_C -->|mueve lead| Etapa_Y
```

> _Este diagrama se genera automáticamente cruzando los `start` handlers con los IDs de bots._

---

## Cómo generar este documento

```bash
# 1. Asegurarse de que los datos estén en PostgreSQL
python scripts/kommo_api.py --all --db
python scripts/kommo_api.py --load-bots data/bots/

# 2. Generar análisis automático (llena las partes "_Auto_")
python scripts/analizar.py --all

# 3. Completar manualmente las partes "_Manual_"
#    (activadores, observaciones, impacto de errores)

# 4. Generar PDF
python scripts/generar_pdf.py --cliente "Nombre del Cliente"
```
