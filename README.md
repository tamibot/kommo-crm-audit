# Sistema de Auditoría y Automatización - Kommo CRM

## Visión General

Este es un **sistema completo y reutilizable** para auditar, documentar, implementar y mantener automatizaciones en Kommo CRM. No es solo un análisis puntual: es un framework que permite desde la auditoría inicial hasta el soporte continuo.

---

## Las 5 Fases del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                    SISTEMA DE AUDITORÍA KOMMO                    │
├─────────────┬──────────────┬──────────────┬──────────┬──────────┤
│  FASE 1     │   FASE 2     │   FASE 3     │  FASE 4  │  FASE 5  │
│  Extracción │ Documentación│ Plan de      │Validación│ Soporte  │
│  de Datos   │ del Estado   │ Acción +     │ de Bots  │ Continuo │
│             │ Actual       │ Guía de Bots │ Creados  │          │
├─────────────┼──────────────┼──────────────┼──────────┼──────────┤
│ • API GET   │ • Flujos     │ • Paso a paso│ • Upload │ • Error  │
│   pipelines │   Mermaid    │   por bot    │   JSON   │   → Doc  │
│ • API GET   │ • Activadores│ • Etapas y   │ • Reglas │   soluc. │
│   campos    │ • Etiquetas  │   campos     │   autom. │ • Solicit│
│ • JSON bots │ • Errores    │ • Plantillas │ • Report │   → Doc  │
│ • Capturas  │ • PDF para   │   WhatsApp   │   errores│   implem.│
│   triggers  │   cliente    │ • Mejoras    │          │          │
└─────────────┴──────────────┴──────────────┴──────────┴──────────┘
```

### Fase 1: Extracción de Datos
**Objetivo:** Obtener toda la información del CRM actual.
- Cliente proporciona accesos (URL + token API)
- Extraer pipelines y etapas vía API
- Extraer campos personalizados vía API
- Cliente exporta JSON de bots activos
- Cliente comparte capturas de activadores

### Fase 2: Documentación del Funcionamiento Actual
**Objetivo:** Generar un documento claro de cómo funciona TODO.
- Diagramas Mermaid de cada bot
- Tabla de etapas por pipeline
- Mapa de campos personalizados y su uso
- Activadores y etiquetas documentados
- Errores críticos detectados
- **Entregable: PDF profesional para el cliente**

### Fase 3: Plan de Acción + Guía de Creación de Bots
**Objetivo:** Guía paso a paso para crear/mejorar bots.
- Mejoras priorizadas por impacto
- Para cada bot nuevo: diagrama, pasos, campos, etapas, plantillas WhatsApp
- Cómo crear campos y etapas desde API
- Referencia de herramientas y acciones del Salesbot
- **Entregable: Guía de implementación ejecutable**

### Fase 4: Validación de Flujos
**Objetivo:** Verificar que los bots creados están bien.
- Cliente sube el JSON del bot creado
- Sistema valida automáticamente contra reglas
- Genera reporte de errores y advertencias
- Confirma que campos/etapas referenciados existen
- **Entregable: Reporte de validación (pass/fail)**

### Fase 5: Sistema de Soporte Continuo
**Objetivo:** Con todo documentado, resolver problemas y nuevas solicitudes.
- Alguien reporta un error → Sistema genera documento de solución
- Alguien solicita nueva funcionalidad → Sistema genera documento de implementación
- Base de conocimiento con todo el contexto del CRM
- **Entregable: Documentos de solución/implementación automáticos**

---

## Instalación Rápida

```bash
# Dependencias
pip install -r requirements.txt

# PostgreSQL
createdb kommo_audit && psql kommo_audit < scripts/schema.sql

# Configurar credenciales
cp credentials/.env.example credentials/.env
# Editar .env con datos del cliente

# Validar conexión
python scripts/kommo_api.py --validate

# Extraer datos
python scripts/kommo_api.py --all --db

# Cargar bots
python scripts/kommo_api.py --load-bots data/bots/

# Analizar
python scripts/analizar.py --all

# Validar un bot creado
python scripts/validar_bot.py data/bots/nuevo_bot.json

# Generar PDF
python scripts/generar_pdf.py --cliente "Empresa X"

# Generar documento de solución para un error/solicitud
python scripts/generar_solucion.py --tipo error --descripcion "Bot envía mensajes duplicados"
python scripts/generar_solucion.py --tipo solicitud --descripcion "Crear bot de seguimiento para leads fríos"
```

---

## Estructura del Proyecto

```
kommo_auditoria/
│
├── README.md                              # Este archivo
├── CLAUDE.md                              # Instrucciones para Claude AI
├── llms.txt                               # Contexto para LLMs
├── requirements.txt                       # Dependencias Python
│
├── credentials/                           # 🔒 Credenciales (NO se sube a git)
│   ├── .env / .env.example                # Variables de entorno
│   └── README.md                          # Guía de cómo obtener tokens
│
├── docs/                                  # 📄 Documentación
│   ├── 00_sistema_auditoria.md            # Documento maestro del sistema
│   ├── 01_documentacion_funcionamiento.md # Template: cómo funciona el CRM
│   ├── 02_plan_accion_guia_bots.md        # Guía paso a paso para crear bots
│   ├── 03_validacion_flujos.md            # Proceso de validación
│   ├── 04_sistema_soporte.md              # Sistema de resolución de problemas
│   ├── referencia_acciones_bot.md         # Todas las acciones del Salesbot
│   ├── reglas_whatsapp.md                 # Regla 24h, plantillas, tiers
│   ├── integracion_postgresql.md          # Setup y queries de PostgreSQL
│   ├── metodologia_analisis.md            # Cómo se hace el análisis
│   ├── guia_implementacion.md             # Guía técnica de implementación
│   ├── estructura_crm.md                  # [Auto] Estructura del CRM
│   ├── diagramas_bots.md                  # [Auto] Diagramas Mermaid
│   ├── errores_detectados.md              # [Auto] Errores encontrados
│   ├── flujo_bots.md                      # Documentación de flujos
│   ├── activadores.md                     # Documentación de triggers
│   ├── etapas_pipeline.md                 # Etapas y pipelines
│   ├── campos_personalizados.md           # Campos custom
│   ├── mejoras.md                         # Propuestas de mejora
│   └── plan_accion.md                     # Plan de acción
│
├── data/                                  # 📊 Datos crudos del CRM
│   ├── pipelines/                         # JSON de pipelines y etapas
│   ├── custom_fields/                     # JSON de campos personalizados
│   ├── bots/                              # JSON de bots exportados
│   ├── capturas/                          # Screenshots de activadores
│   └── validaciones/                      # Reportes de validación
│
├── soluciones/                            # 📋 Documentos generados
│   ├── errores/                           # Soluciones a errores reportados
│   └── solicitudes/                       # Implementaciones de solicitudes
│
└── scripts/                               # 🔧 Scripts
    ├── kommo_api.py                       # Extracción de datos vía API
    ├── analizar.py                        # Análisis y diagramas Mermaid
    ├── validar_bot.py                     # Validación de bots creados
    ├── generar_pdf.py                     # Generación del PDF final
    ├── generar_solucion.py                # Generador de docs de solución
    └── schema.sql                         # Schema de PostgreSQL
```

---

## Documentación Completa

| Documento | Propósito |
|-----------|-----------|
| `docs/00_sistema_auditoria.md` | **Leer primero** - Explica todo el sistema |
| `docs/01_documentacion_funcionamiento.md` | Template para documentar el CRM del cliente |
| `docs/02_plan_accion_guia_bots.md` | Guía para crear bots con pasos detallados |
| `docs/03_validacion_flujos.md` | Cómo validar bots creados |
| `docs/04_sistema_soporte.md` | Cómo usar el sistema para resolver errores y solicitudes |
| `docs/referencia_acciones_bot.md` | Referencia técnica de todas las acciones |
| `docs/reglas_whatsapp.md` | Todo sobre WhatsApp Business en Kommo |
| `credentials/README.md` | Cómo obtener y validar tokens |
