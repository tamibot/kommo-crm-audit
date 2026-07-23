# 🤖 Kommo CRM Audit System

### Sistema Inteligente de Auditoría, Documentación y Automatización para Kommo CRM

> 🚀 Un framework open-source que convierte la auditoría de tu CRM en un **sistema vivo**: documenta tus bots, detecta errores, guía la implementación, valida flujos y resuelve problemas automáticamente.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14%2B-336791?logo=postgresql&logoColor=white)](https://postgresql.org)
[![Kommo](https://img.shields.io/badge/Kommo-CRM-orange)](https://kommo.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen)]()

---

## 🎯 ¿Qué problema resuelve?

La mayoría de auditorías de CRM terminan en un PDF que nadie vuelve a abrir. **Este proyecto es diferente:**

```
❌ Auditoría tradicional          ✅ Este sistema
─────────────────────             ──────────────────────
📄 PDF estático                   🔄 Sistema vivo y actualizable
🤷 "Aquí están los errores"       🔧 "Aquí está cómo solucionarlo paso a paso"
📊 Solo diagnóstico               🤖 Diagnóstico + Implementación + Validación
⏰ Se entrega y se olvida         ♻️  Soporte continuo con resolución automática
```

---

## 🏗️ Las 5 Fases del Sistema

```mermaid
flowchart LR
    F1["🔍 FASE 1\nExtracción\nde Datos"]
    F2["📄 FASE 2\nDocumentación\ndel CRM"]
    F3["🛠️ FASE 3\nPlan de Acción\n+ Guía de Bots"]
    F4["✅ FASE 4\nValidación\nde Flujos"]
    F5["🛡️ FASE 5\nSoporte\nContinuo"]

    F1 --> F2 --> F3 --> F4 --> F5
    F5 -.->|Retroalimentación| F4
```

---

### 🔍 Fase 1: Extracción de Datos

> Conectamos con la API de Kommo y obtenemos toda la información del CRM automáticamente.

```mermaid
flowchart TD
    A["🔑 Cliente da accesos\nURL + Token API"] --> B["📡 API: GET pipelines\n+ etapas"]
    B --> C["📡 API: GET campos\npersonalizados"]
    C --> D["📦 Cliente exporta\nJSON de bots"]
    D --> E["📸 Cliente comparte\ncapturas de triggers"]
    E --> F["🗄️ Todo se guarda\nen PostgreSQL"]

    style A fill:#4CAF50,color:#fff
    style F fill:#2196F3,color:#fff
```

**¿Qué se extrae?**
| 📡 Dato | 🔧 Cómo | 📁 Dónde se guarda |
|---------|---------|-------------------|
| Pipelines y etapas | `GET /api/v4/leads/pipelines` | PostgreSQL + `data/pipelines/` |
| Campos de leads | `GET /api/v4/leads/custom_fields` | PostgreSQL + `data/custom_fields/` |
| Campos de contactos | `GET /api/v4/contacts/custom_fields` | PostgreSQL + `data/custom_fields/` |
| Campos de empresas | `GET /api/v4/companies/custom_fields` | PostgreSQL + `data/custom_fields/` |
| Bots (Salesbot) | Cliente exporta JSON | PostgreSQL + `data/bots/` |
| Activadores | Cliente comparte capturas | `data/capturas/` |

---

### 📄 Fase 2: Documentación del Estado Actual

> Generamos diagramas de cada bot, mapeamos todo y producimos un **PDF profesional** para el cliente.

```mermaid
flowchart TD
    DB["🗄️ Datos en PostgreSQL"] --> AN["🔬 Análisis automático"]
    AN --> D1["📊 Diagramas Mermaid\npor cada bot"]
    AN --> D2["📋 Mapa de pipelines\ny etapas"]
    AN --> D3["🏷️ Inventario de campos\ny etiquetas"]
    AN --> D4["🐛 Detección automática\nde errores"]
    D1 --> PDF["📄 PDF Profesional\npara el cliente"]
    D2 --> PDF
    D3 --> PDF
    D4 --> PDF

    style PDF fill:#FF9800,color:#fff
    style DB fill:#2196F3,color:#fff
```

**Ejemplo: Así se documenta un bot automáticamente:**
```mermaid
flowchart TD
    START(["🟢 Inicio"]) --> MSG["📨 Enviar mensaje\n'Hola {{contact.name}}'"]
    MSG --> WAIT{"⏳ Esperar respuesta\n+ ⏱️ Timer 24h"}
    WAIT -->|"💬 Respondió"| MOVE["📊 Mover a etapa\n'Contactado'"]
    WAIT -->|"⏰ Timer expiró"| TASK["📝 Crear tarea\n'Contactar manualmente'"]
    MOVE --> FIELD["✏️ Establecer campo\nEstado = 'Respondió'"]
    FIELD --> FIN(["🔴 Fin"])
    TASK --> NOTE["📌 Agregar nota\n'Lead no respondió en 24h'"]
    NOTE --> FIN
```

**¿Qué errores se detectan? 🐛**
| Severidad | Error | Impacto |
|-----------|-------|---------|
| 🔴 Crítico | Bot inicia otro sin detenerse | Mensajes duplicados |
| 🔴 Crítico | Campo/etapa referenciado no existe | Bot falla silenciosamente |
| 🟡 Alto | Mensaje sin manejo de error | Fallo sin notificación |
| 🟡 Alto | Espera sin timer de respaldo | Bot colgado indefinidamente |
| 🟠 Medio | Envío fuera de ventana 24h sin plantilla | Mensaje no entregado |

---

### 🛠️ Fase 3: Plan de Acción + Guía de Bots

> No solo decimos "qué está mal" — damos una **guía paso a paso** de cómo crear cada bot.

```mermaid
flowchart TD
    MEJORAS["📋 Mejoras priorizadas\nimpacto vs esfuerzo"] --> BOT_GUIDE

    subgraph BOT_GUIDE["🤖 Guía por cada bot"]
        B1["1️⃣ Verificar campos\nnecesarios via API"]
        B2["2️⃣ Verificar/crear\netapas via API"]
        B3["3️⃣ Crear plantillas\nWhatsApp si aplica"]
        B4["4️⃣ Construir bot\nen Kommo Salesbot"]
        B5["5️⃣ Configurar\nactivador/trigger"]
        B6["6️⃣ Exportar JSON\ny validar"]
        B1 --> B2 --> B3 --> B4 --> B5 --> B6
    end

    BOT_GUIDE --> IMPL["🚀 Implementación"]

    style MEJORAS fill:#9C27B0,color:#fff
    style IMPL fill:#4CAF50,color:#fff
```

**Lo que incluye la guía:**
- 🎯 **Diagrama Mermaid** del flujo propuesto para cada bot
- 📝 **Instrucciones nodo por nodo** (qué mensaje, qué campo, qué etapa)
- 🔧 **Comandos API** para crear campos y etapas desde terminal
- 📱 **Plantillas WhatsApp** necesarias (con la regla de las 24h)
- ⚠️ **Buenas prácticas** (etiquetas de control, manejo de errores, timeouts)

---

### ✅ Fase 4: Validación de Flujos

> El cliente crea el bot siguiendo la guía, lo exporta como JSON, y el sistema lo **valida automáticamente**.

```mermaid
flowchart TD
    CREATE["🔨 Cliente crea bot\nsiguiendo la guía"] --> EXPORT["📦 Exportar JSON"]
    EXPORT --> VALIDATE["🔍 python validar_bot.py\nbot.json --db"]
    VALIDATE --> CHECK{"¿Pasó las\n20+ reglas?"}
    CHECK -->|"✅ PASS"| APPROVE["🎉 Bot aprobado\ny documentado"]
    CHECK -->|"❌ FAIL"| REPORT["📋 Reporte de errores\ncon correcciones"]
    REPORT --> FIX["🔧 Corregir\nen Kommo"]
    FIX --> EXPORT
    APPROVE --> ACTIVATE["🚀 Activar\nen producción"]

    style APPROVE fill:#4CAF50,color:#fff
    style REPORT fill:#f44336,color:#fff
    style ACTIVATE fill:#2196F3,color:#fff
```

**Reglas que valida automáticamente:**

| ✅ | Regla | ¿Por qué importa? |
|----|-------|--------------------|
| 1 | Estructura JSON válida | Bot no se rompe |
| 2 | Handlers reconocidos | No hay acciones desconocidas |
| 3 | Campos referenciados existen en DB | Bot no falla al ejecutar |
| 4 | Etapas referenciadas existen en DB | Lead no se pierde |
| 5 | Bot se detiene después de iniciar otro | Sin mensajes duplicados |
| 6 | send_message tiene on_error | Errores no pasan desapercibidos |
| 7 | Esperas tienen timer de respaldo | Bot no se cuelga |
| 8 | Etiquetas de control presentes | Sin re-ejecuciones |
| 9 | Sin bucles infinitos | Bot no se ejecuta para siempre |
| 10 | WhatsApp: plantillas fuera de 24h | Mensajes se entregan |

---

### 🛡️ Fase 5: Soporte Continuo

> Aquí es donde el sistema realmente brilla. Con todo documentado y en PostgreSQL, **cualquier persona puede reportar un error o solicitar algo nuevo** y recibir un documento detallado para resolverlo.

```mermaid
flowchart TD
    subgraph INPUT["📝 Entrada"]
        ERROR["🐛 'El bot envía\nmensajes duplicados'"]
        REQUEST["💡 'Necesito un bot\nde seguimiento'"]
    end

    ERROR --> ANALYZE_E["🔍 Buscar bots relacionados\nen PostgreSQL"]
    REQUEST --> ANALYZE_R["🔍 Identificar pipelines,\ncampos y etapas disponibles"]

    ANALYZE_E --> PATTERN["🧠 Cruzar con patrones\nde errores conocidos"]
    ANALYZE_R --> DESIGN["📐 Diseñar flujo\ncon recursos existentes"]

    PATTERN --> DOC_E["📄 Documento de Solución\n• Diagnóstico\n• Pasos para corregir\n• Validación post-fix"]
    DESIGN --> DOC_R["📄 Documento de Implementación\n• Diagrama Mermaid\n• Guía paso a paso\n• Campos/etapas/plantillas"]

    DOC_E --> KB["📚 Base de\nConocimiento"]
    DOC_R --> KB
    KB -.->|"Mejora soluciones\nfuturas"| PATTERN
    KB -.->|"Mejora diseños\nfuturos"| DESIGN

    style DOC_E fill:#FF9800,color:#fff
    style DOC_R fill:#4CAF50,color:#fff
    style KB fill:#9C27B0,color:#fff
```

```bash
# 🐛 Reportar un error
python scripts/generar_solucion.py --tipo error \
  --descripcion "El bot de seguimiento envía mensajes duplicados"

# 💡 Solicitar nueva funcionalidad
python scripts/generar_solucion.py --tipo solicitud \
  --descripcion "Crear bot de reactivación para leads inactivos por 7 días"
```

**El sistema genera documentos que incluyen:**
- 🔍 Diagnóstico basado en datos reales del CRM
- 🔧 Pasos concretos para solucionar o implementar
- 📊 Queries SQL de verificación
- ✅ Checklist de validación post-corrección
- 📚 Se guarda como referencia para casos futuros

---

## 🔐 Credenciales

Este repositorio es **público** y no contiene ninguna credencial. Cada quien usa
las suyas.

```bash
cp credentials/.env.example credentials/.env
# editar credentials/.env con los datos de TU cuenta Kommo
```

`credentials/.env` está en `.gitignore` y **nunca debe commitearse**. Antes de
tu primer push:

```bash
git check-ignore credentials/.env   # debe imprimir la ruta
git ls-files | grep -c "credentials/.env$"   # debe imprimir 0
```

> Añadir un archivo al `.gitignore` **no lo deja de rastrear** si ya se
> commiteó antes. En ese caso hace falta `git rm --cached <archivo>`, y los
> valores que estuvieron en el historial deben considerarse comprometidos y
> rotarse.

Cómo obtener el token de API de Kommo: [`credentials/README.md`](credentials/README.md).

### Límite de la API de Kommo

Kommo permite **6 solicitudes por segundo por cuenta**. Excederlo bloquea la
cuenta entera —no solo tu IP— y el equipo de Kommo debe desbloquearla a mano.
Para cargas masivas: secuencial con `sleep >= 0.25s`, máximo 3 procesos en
paralelo, y prueba con 5–10 registros antes de lanzar.

---

## ⚡ Inicio Rápido

```bash
# 1️⃣ Clonar el repositorio
git clone https://github.com/tamibot/kommo-crm-audit.git
cd kommo-crm-audit

# 2️⃣ Instalar dependencias
pip install -r requirements.txt

# 3️⃣ Configurar base de datos
createdb kommo_audit
psql kommo_audit < scripts/schema.sql

# 4️⃣ Configurar credenciales del cliente
cp credentials/.env.example credentials/.env
# Editar .env con los datos del cliente (ver credentials/README.md)

# 5️⃣ Validar conexión
python scripts/kommo_api.py --validate

# 6️⃣ Extraer datos del CRM
python scripts/kommo_api.py --all --db

# 7️⃣ Cargar bots del cliente
python scripts/kommo_api.py --load-bots data/bots/

# 8️⃣ Ejecutar análisis completo
python scripts/analizar.py --all

# 9️⃣ Generar PDF para el cliente
python scripts/generar_pdf.py --cliente "Nombre del Cliente"

# 🔟 Validar un bot creado
python scripts/validar_bot.py data/bots/nuevo_bot.json --db
```

---

## 📂 Estructura del Proyecto

```
kommo-crm-audit/
│
├── 📖 README.md                              ← Estás aquí
├── 🤖 CLAUDE.md                              ← Guía para LLMs / AI asistentes
├── 📋 llms.txt                               ← Contexto técnico para LLMs
├── 📦 requirements.txt                       ← Dependencias Python
│
├── 🔒 credentials/                           ← Credenciales (NO se sube)
│   ├── .env.example                          ← Template de variables
│   └── README.md                             ← Guía de cómo obtener tokens
│
├── 📄 docs/                                  ← Documentación completa
│   ├── 00_sistema_auditoria.md               ← 🗺️ Documento maestro
│   ├── 01_documentacion_funcionamiento.md    ← 📊 Template de documentación
│   ├── 02_plan_accion_guia_bots.md           ← 🛠️ Guía para crear bots
│   ├── 03_validacion_flujos.md               ← ✅ Proceso de validación
│   ├── 04_sistema_soporte.md                 ← 🛡️ Sistema de soporte
│   ├── referencia_acciones_bot.md            ← 🤖 Todas las acciones Salesbot
│   ├── reglas_whatsapp.md                    ← 📱 Regla 24h, plantillas
│   ├── integracion_postgresql.md             ← 🗄️ Schema y queries
│   └── ...                                   ← Más docs generados
│
├── 📊 data/                                  ← Datos del CRM
│   ├── bots/ejemplo_bot.json                 ← 📦 Bot de ejemplo
│   ├── pipelines/                            ← JSON de pipelines
│   ├── custom_fields/                        ← JSON de campos
│   └── capturas/                             ← Screenshots de triggers
│
├── 📋 soluciones/                            ← Docs generados (Fase 5)
│   ├── errores/                              ← Soluciones a errores
│   └── solicitudes/                          ← Implementaciones nuevas
│
└── 🔧 scripts/                               ← Automatización
    ├── kommo_api.py                          ← Extracción vía API
    ├── analizar.py                           ← Análisis + diagramas Mermaid
    ├── validar_bot.py                        ← Validación de bots (20+ reglas)
    ├── generar_solucion.py                   ← Generador de docs de solución
    ├── generar_pdf.py                        ← PDF profesional
    └── schema.sql                            ← Schema PostgreSQL
```

---

## 📖 Documentación

| 📄 Documento | 🎯 Para qué sirve | 👤 Audiencia |
|-------------|-------------------|-------------|
| [`00_sistema_auditoria.md`](docs/00_sistema_auditoria.md) | 🗺️ Entender todo el sistema | Todos |
| [`01_documentacion_funcionamiento.md`](docs/01_documentacion_funcionamiento.md) | 📊 Template para documentar CRM | Equipo técnico |
| [`02_plan_accion_guia_bots.md`](docs/02_plan_accion_guia_bots.md) | 🛠️ Guía paso a paso para crear bots | Equipo técnico |
| [`03_validacion_flujos.md`](docs/03_validacion_flujos.md) | ✅ Cómo validar bots creados | Equipo técnico |
| [`04_sistema_soporte.md`](docs/04_sistema_soporte.md) | 🛡️ Resolver errores y nuevas solicitudes | Todos |
| [`referencia_acciones_bot.md`](docs/referencia_acciones_bot.md) | 🤖 Todas las acciones del Salesbot | Desarrolladores |
| [`reglas_whatsapp.md`](docs/reglas_whatsapp.md) | 📱 Ventana 24h, plantillas, tiers | Todos |
| [`credentials/README.md`](credentials/README.md) | 🔑 Cómo obtener tokens de API | Setup inicial |

---

## 🔮 Visión a Futuro

Este proyecto no termina con la auditoría. El objetivo es crear un **ecosistema completo** que escale:

```mermaid
flowchart TD
    AUDIT["🔍 Auditoría Inicial\n(una vez)"] --> SYSTEM["🏗️ Sistema Documentado\n(PostgreSQL + docs)"]
    SYSTEM --> SCALE

    subgraph SCALE["🚀 Escalamiento Continuo"]
        S1["🐛 Resolución automática\nde errores"]
        S2["💡 Generación de docs\npara nuevas funcionalidades"]
        S3["✅ Validación automática\nde bots creados"]
        S4["📊 Métricas y reportes\nde rendimiento"]
        S5["🤖 Asistente AI que conoce\ntodo tu CRM"]
    end

    SCALE --> VALUE["💎 Valor Continuo\n• Menos errores\n• Implementación más rápida\n• Documentación siempre actualizada\n• Soporte 24/7 basado en datos"]

    style AUDIT fill:#2196F3,color:#fff
    style SYSTEM fill:#FF9800,color:#fff
    style VALUE fill:#4CAF50,color:#fff
```

**Después de la auditoría, el sistema permite:**

- 🐛 **Levantar errores rápidamente** → El sistema ya conoce todos los bots y genera soluciones basadas en datos reales
- 💡 **Implementar nuevas funcionalidades** → Con la guía paso a paso y la validación automática
- 📈 **Escalar la automatización** → Cada bot nuevo se valida y documenta automáticamente
- 🤖 **Asistente inteligente** → Una LLM con acceso al contexto completo puede resolver consultas al instante

---

## 🤝 ¡Buscamos Colaboradores!

Estamos constantemente mejorando este sistema y buscamos personas que quieran contribuir. Si te interesa:

- 🔧 **Desarrolladores** que quieran mejorar los scripts de análisis y validación
- 📊 **Consultores CRM** que quieran aportar mejores prácticas y patrones
- 📱 **Expertos en WhatsApp Business** que conozcan las últimas reglas y optimizaciones
- 📄 **Documentadores** que ayuden a mejorar las guías y tutoriales
- 🧪 **Testers** que prueben el sistema con diferentes cuentas de Kommo

### 📬 Contáctanos

| Canal | Contacto |
|-------|----------|
| 📧 **Email** | [mvelascoo@tamibot.com](mailto:mvelascoo@tamibot.com) |
| 📱 **WhatsApp** | [+51 995 547 575](https://wa.me/51995547575) |
| 🐙 **GitHub** | [Crear un Issue](https://github.com/tamibot/kommo-crm-audit/issues) |

> 💬 _¿Tienes una cuenta de Kommo y quieres probar el sistema? ¡Escríbenos! Estamos buscando cases de uso reales para seguir mejorando._

---

## 📄 Licencia

Este proyecto es open-source bajo la licencia MIT. Puedes usarlo, modificarlo y distribuirlo libremente.

---

<div align="center">

**Hecho con 🤖 por [Tamibot](https://github.com/tamibot)**

_Automatizando CRMs, un bot a la vez._

</div>
