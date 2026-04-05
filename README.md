# Kommo CRM - Auditoría de Bots y Flujos

## Objetivo
Auditoría completa del CRM Kommo del cliente: documentar flujos de bots, activadores, etapas del pipeline, campos personalizados, detectar errores, proponer mejoras y entregar un plan de acción ejecutable en formato PDF.

---

## Requisitos del Cliente

### 1. Accesos al CRM Kommo
- **URL del CRM**: `https://SUBDOMINIO.kommo.com`
- **Email y contraseña** de cuenta con rol de **administrador**
- Crear integración privada para obtener **token API** (ver `credentials/README.md`)

### 2. Datos que necesitamos del cliente
| # | Dato | Cómo obtenerlo | Dónde guardarlo |
|---|------|----------------|-----------------|
| 1 | URL del CRM | Cliente la proporciona | `credentials/.env` |
| 2 | Token API | Crear integración en Kommo (ver guía) | `credentials/.env` |
| 3 | JSON de bots activos | Exportar desde Salesbot (ver guía abajo) | `data/bots/` |
| 4 | Capturas de activadores | Screenshots de cada trigger | `data/capturas/` |
| 5 | Info de planes WhatsApp | Cliente nos informa | `docs/reglas_whatsapp.md` |
| 6 | Planes futuros del CRM | Reunión con cliente | `docs/mejoras.md` |

### 3. Datos que extraemos por API (automático)
- Etapas del pipeline → `GET /api/v4/leads/pipelines`
- Campos personalizados de leads → `GET /api/v4/leads/custom_fields`
- Campos personalizados de contactos → `GET /api/v4/contacts/custom_fields`
- Campos personalizados de empresas → `GET /api/v4/companies/custom_fields`

---

## Instalación

```bash
# 1. Clonar y entrar al proyecto
cd kommo_auditoria

# 2. Instalar dependencias Python
pip install requests python-dotenv psycopg2-binary markdown weasyprint

# 3. Configurar credenciales
cp credentials/.env.example credentials/.env
# Editar .env con los datos del cliente

# 4. Crear base de datos PostgreSQL
createdb kommo_audit
psql kommo_audit < scripts/schema.sql

# 5. Validar conexión
python scripts/kommo_api.py --validate
```

---

## Uso

### Paso 1: Extraer datos de la API
```bash
python scripts/kommo_api.py --all --db
```

### Paso 2: Cargar bots del cliente
```bash
# Colocar los JSON de bots en data/bots/
python scripts/kommo_api.py --load-bots data/bots/
```

### Paso 3: Análisis automático
```bash
python scripts/analizar.py --all
```

### Paso 4: Generar PDF
```bash
python scripts/generar_pdf.py --cliente "Nombre del Cliente"
```

---

## Estructura del Proyecto

```
kommo_auditoria/
├── README.md                           # Este archivo
├── CLAUDE.md                           # Instrucciones para Claude AI
├── llms.txt                            # Contexto para LLMs
│
├── credentials/                        # 🔒 Credenciales (NO se sube a git)
│   ├── .env                            # Variables de entorno
│   └── README.md                       # Guía de cómo obtener tokens
│
├── docs/                               # 📄 Documentación generada
│   ├── metodologia_analisis.md         # Cómo se hace el análisis
│   ├── guia_implementacion.md          # Paso a paso completo
│   ├── referencia_acciones_bot.md      # Todas las acciones del Salesbot
│   ├── reglas_whatsapp.md              # Regla 24h, plantillas, tiers
│   ├── integracion_postgresql.md       # Setup y queries de PostgreSQL
│   ├── estructura_crm.md              # [Auto] Estructura extraída del CRM
│   ├── diagramas_bots.md             # [Auto] Diagramas Mermaid de bots
│   ├── errores_detectados.md         # [Auto] Errores encontrados
│   ├── flujo_bots.md                  # Documentación de flujos
│   ├── activadores.md                 # Documentación de triggers
│   ├── etapas_pipeline.md             # Etapas y pipelines
│   ├── campos_personalizados.md       # Campos custom
│   ├── mejoras.md                     # Propuestas de mejora
│   └── plan_accion.md                 # Plan de acción
│
├── data/                               # 📊 Datos crudos del CRM
│   ├── pipelines/                      # JSON de pipelines y etapas
│   ├── custom_fields/                  # JSON de campos personalizados
│   ├── bots/                           # JSON de bots exportados
│   └── capturas/                       # Screenshots de activadores
│
└── scripts/                            # 🔧 Scripts de automatización
    ├── kommo_api.py                    # Extracción de datos vía API
    ├── analizar.py                     # Análisis y generación de diagramas
    ├── generar_pdf.py                  # Generación del PDF final
    └── schema.sql                      # Schema de PostgreSQL
```

---

## Cómo Exportar JSON de los Salesbots

### Opción A: Desde la interfaz de Kommo
1. Ir a **Configuración > Comunicaciones > Salesbot**
2. Abrir cada bot activo
3. Menú **⋮** → **Exportar**
4. Guardar como `.json` en `data/bots/`

### Opción B: Vía DevTools del navegador
1. Abrir el bot en Kommo
2. **F12** → pestaña **Network**
3. Recargar → buscar el request del bot
4. Clic derecho → **Copy response** → guardar como `.json`

---

## Información sobre Disparadores (Triggers)

Para poder documentar correctamente los activadores, el cliente debe informar:
- **Qué evento dispara cada bot** (nuevo lead, cambio de etapa, mensaje entrante, etc.)
- **Condiciones/filtros** del trigger (pipeline específico, etiqueta, campo)
- **Capturas de pantalla** de la configuración del trigger en Kommo

Esto es clave para entender la lógica completa del CRM automatizado.

---

## Entregables

| # | Entregable | Formato | Descripción |
|---|-----------|---------|-------------|
| 1 | Informe de auditoría | PDF | Documento completo con flujos, diagramas y análisis |
| 2 | Errores detectados | MD/PDF | Lista de errores críticos y advertencias |
| 3 | Propuestas de mejora | MD/PDF | Mejoras priorizadas por impacto vs esfuerzo |
| 4 | Plan de acción | MD/PDF | Timeline por fases con responsables |
| 5 | Guía de bots nuevos | MD | Especificaciones de bots a crear |
| 6 | Base de datos | PostgreSQL | Datos estructurados para consultas |

---

## Notas Importantes

### Sobre la API de Kommo
- Rate limit: máximo **7 requests por segundo**
- Los tokens expiran cada **24 horas** → usar refresh_token
- Se pueden **crear campos y etapas desde la terminal** vía API

### Sobre WhatsApp
- Regla de las **24 horas**: después de ese tiempo solo se pueden usar plantillas aprobadas
- Las plantillas tardan **1-48h** en ser aprobadas por Meta
- Ver `docs/reglas_whatsapp.md` para detalles completos

### Sobre los bots
- **Siempre detener un bot antes de iniciar otro** para evitar duplicados
- Los bots de seguimiento requieren plantillas de WhatsApp
- Ver `docs/referencia_acciones_bot.md` para todas las acciones disponibles
