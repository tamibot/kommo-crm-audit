# Metodología de Análisis de Bots y Flujos

## Proceso General

```mermaid
flowchart TD
    A[1. Recolección de Datos] --> B[2. Carga en PostgreSQL]
    B --> C[3. Análisis de Estructura]
    C --> D[4. Mapeo de Flujos con Mermaid]
    D --> E[5. Identificación de Errores]
    E --> F[6. Propuestas de Mejora]
    F --> G[7. Plan de Acción]
    G --> H[8. Generación de PDF]
    H --> I[9. Presentación al Cliente]
```

---

## Fase 1: Recolección de Datos

### 1.1 Datos de API (automatizado)
```bash
python scripts/kommo_api.py --all --db
```
Esto extrae:
- Pipelines y etapas → `data/pipelines/`
- Campos personalizados (leads, contactos, empresas) → `data/custom_fields/`
- Etiquetas → `data/tags/`

### 1.2 Datos del cliente (manual)
El cliente debe proporcionar:
- [ ] JSON de cada bot activo (exportado desde Kommo > Salesbot)
- [ ] Capturas de los activadores de cada bot
- [ ] Lista de planes de WhatsApp/mensajería activos
- [ ] Información sobre planes futuros del CRM

### Cómo exportar JSON de un Salesbot
1. Ir a **Kommo > Configuración > Comunicaciones > Salesbot**
2. Abrir el bot que desea exportar
3. Hacer clic en los **3 puntos** (menú) arriba a la derecha
4. Seleccionar **"Exportar"** o copiar el JSON desde la URL de la API
5. Guardar el archivo como `nombre_del_bot.json` en `data/bots/`

> **Alternativa:** Si el cliente da acceso, se puede obtener vía la interfaz web abriendo las DevTools del navegador (F12 > Network) y capturando el request cuando se abre un bot.

---

## Fase 2: Carga en PostgreSQL

```bash
python scripts/kommo_api.py --load-bots data/bots/
python scripts/kommo_api.py --load-triggers data/capturas/
```

Esto parsea cada JSON de bot y almacena:
- Metadatos del bot (nombre, cantidad de pasos)
- Cada paso individual con su handler y parámetros
- Referencias a pipelines, etapas y campos usados
- Relaciones bot-a-bot (cuando uno inicia otro)

---

## Fase 3: Análisis de Estructura

### 3.1 Mapa de relaciones entre bots
Consultar la base de datos para identificar:
- ¿Qué bots llaman a otros bots?
- ¿Qué bots comparten el mismo pipeline?
- ¿Hay bots que mueven leads a la misma etapa?

```mermaid
graph LR
    Bot_A -->|inicia| Bot_B
    Bot_A -->|inicia| Bot_C
    Bot_B -->|mueve a etapa| E1[Etapa: Contactado]
    Bot_C -->|mueve a etapa| E2[Etapa: Calificado]
    Bot_D -->|inicia| Bot_B
```

### 3.2 Análisis por pipeline
Para cada pipeline, identificar:
- Qué bots operan en cada etapa
- Cómo se mueve un lead entre etapas
- Qué campos se modifican en cada transición

```mermaid
flowchart LR
    subgraph Pipeline_Ventas["Pipeline: Ventas"]
        E1[Nuevo Lead] -->|Bot A| E2[Contactado]
        E2 -->|Bot B| E3[Calificado]
        E3 -->|Bot C| E4[Propuesta]
        E4 -->|Manual| E5[Ganado]
        E4 -->|Bot D| E6[Perdido]
    end
```

### 3.3 Análisis de cada bot individual
Para cada bot, generar un diagrama Mermaid:

```mermaid
flowchart TD
    START([Inicio]) --> MSG1[Enviar mensaje de bienvenida]
    MSG1 --> WAIT1{Esperar respuesta}
    WAIT1 -->|Mensaje recibido| TIMER[Esperar 60 seg]
    TIMER --> CHANGE[Cambiar etapa: Contactado]
    CHANGE --> FIELD[Establecer campo: Estado = Activo]
    FIELD --> DIST{Round Robin}
    DIST -->|50%| BOT2[Iniciar Bot Seguimiento]
    DIST -->|50%| FIN1([Fin])
    BOT2 --> FIN2([Fin])
```

---

## Fase 4: Mapeo Detallado con Mermaid

### Formato estándar para documentar cada bot

```markdown
### Bot: [Nombre del Bot]

**ID:** [ID del bot]
**Estado:** Activo / Inactivo
**Pipeline:** [Nombre del pipeline]
**Activador:** [Descripción del trigger]

#### Diagrama de Flujo
[Diagrama Mermaid aquí]

#### Tabla de Pasos
| Paso | Acción | Detalle | Siguiente |
|------|--------|---------|-----------|
| 0 | send_message | "Hola {{contact.name}}" | 1 |
| 1 | wait | Espera mensaje | 2 |
| 2 | wait | Timer 60s | 3 |
| 3 | change_status | Pipeline X → Etapa Y | 4 |
| ... | ... | ... | ... |

#### Variables Utilizadas
- {{contact.name}} - Nombre del contacto
- {{lead.cf.1248115}} - Campo: [Nombre del campo]

#### Integraciones
- WhatsApp (chat_source: 37358)

#### Observaciones
- [Lista de observaciones, errores o mejoras]
```

---

## Fase 5: Identificación de Errores y Problemas

### Checklist de errores comunes

#### Errores Críticos
- [ ] **Bots que no terminan:** Bot inicia otro sin detenerse → mensajes duplicados
- [ ] **Bucles infinitos:** Bot A inicia Bot B que inicia Bot A
- [ ] **Mensajes fuera de ventana 24h:** Envío libre cuando debería usar plantilla
- [ ] **Campos inexistentes:** Bot referencia campos que no existen en el CRM
- [ ] **Etapas eliminadas:** Bot mueve a etapa que ya no existe

#### Errores de Diseño
- [ ] **Sin manejo de errores:** `on_error` es `null` en `send_message`
- [ ] **Esperas infinitas:** `wait` sin timeout/temporizador de respaldo
- [ ] **Sin etiquetas de control:** No se marca qué bot está activo
- [ ] **Responsable no asignado:** Lead sin responsable después de acciones
- [ ] **Datos no validados:** Se establece campo sin validar valor

#### Errores de Rendimiento
- [ ] **Bots redundantes:** Múltiples bots hacen lo mismo
- [ ] **Etapas vacías:** Etapas del pipeline sin ningún bot asociado
- [ ] **Campos sin uso:** Campos personalizados que ningún bot utiliza
- [ ] **Distribución desbalanceada:** Round robin que no distribuye equitativamente

---

## Fase 6: Propuestas de Mejora

### Categorías de mejoras

#### A. Quick Wins (Bajo esfuerzo, Alto impacto)
- Agregar `on_error` a todos los nodos de envío de mensajes
- Agregar etiquetas de control de bots activos
- Agregar notas automáticas de auditoría

#### B. Optimizaciones (Medio esfuerzo, Alto impacto)
- Consolidar bots redundantes
- Crear bot de seguimiento automatizado
- Implementar lógica de ventana 24h WhatsApp

#### C. Nuevas Funcionalidades (Alto esfuerzo, Alto impacto)
- Nuevos bots para etapas sin automatización
- Integración con webhooks externos
- Automatización de reportes

---

## Fase 7: Formato del Documento Final

El documento PDF final debe contener:

1. **Portada**
   - Nombre del cliente
   - Fecha de auditoría
   - Equipo auditor

2. **Índice**

3. **Resumen Ejecutivo**
   - Hallazgos principales
   - Estadísticas clave (# bots, # pipelines, # campos)
   - Nivel de madurez del CRM

4. **Arquitectura Actual**
   - Mapa general de pipelines
   - Mapa de relaciones entre bots
   - Diagrama de integraciones

5. **Detalle por Bot**
   - Diagrama Mermaid
   - Tabla de pasos
   - Activadores
   - Variables y campos

6. **Campos Personalizados**
   - Inventario completo
   - Análisis de uso (usados vs. sin uso)

7. **Errores y Problemas Identificados**
   - Tabla priorizada
   - Impacto estimado

8. **Propuestas de Mejora**
   - Matriz de priorización
   - Detalle de cada mejora

9. **Plan de Acción**
   - Timeline por fases
   - Responsables
   - Métricas de éxito

---

## Generación del PDF

```bash
python scripts/generar_pdf.py
```

El script combina todos los documentos de `docs/` en un solo PDF con formato profesional, incluyendo los diagramas Mermaid renderizados como imágenes.
