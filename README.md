# Kommo CRM - Auditoría de Bots y Flujos

## Objetivo
Auditoría completa del CRM Kommo del cliente: documentar flujos de bots, activadores, etapas del pipeline, campos personalizados, y generar un plan de mejoras.

---

## Requisitos del Cliente

### 1. Accesos al CRM Kommo
- **Usuario y contraseña** de Kommo CRM (o cuenta con permisos de administrador)
- **Subdominio** de Kommo (ej: `empresa.kommo.com`)

### 2. Datos a extraer vía API
- Etapas del pipeline (`GET /api/v4/leads/pipelines`)
- Campos personalizados (`GET /api/v4/leads/custom_fields`)
- Contactos y sus campos (`GET /api/v4/contacts/custom_fields`)

### 3. Información de Bots
- **JSON completo** de cada bot activo (exportado desde Kommo > Salesbot)
- **Capturas de pantalla** de los activadores de cada bot (triggers/condiciones)
- Lista de bots activos vs inactivos

---

## Estructura del Proyecto

```
kommo_auditoria/
├── README.md                    # Este archivo
├── CLAUDE.md                    # Instrucciones para Claude
├── credentials/                 # Credenciales (NO subir a repos públicos)
│   ├── .env                     # Variables de entorno
│   └── README.md                # Instrucciones de credenciales
├── docs/                        # Documentación generada
│   ├── flujo_bots.md            # Documentación de flujos de bots
│   ├── activadores.md           # Documentación de activadores
│   ├── etapas_pipeline.md       # Etapas y pipelines
│   ├── campos_personalizados.md # Campos custom
│   ├── mejoras.md               # Propuestas de mejora
│   └── plan_accion.md           # Plan de acción
├── data/                        # Datos crudos del CRM
│   ├── pipelines/               # JSON de pipelines y etapas
│   ├── custom_fields/           # JSON de campos personalizados
│   ├── bots/                    # JSON de bots exportados
│   └── capturas/                # Screenshots de activadores
├── scripts/                     # Scripts de extracción
│   └── kommo_api.py             # Script para consultar API de Kommo
└── llms.txt                     # Contexto para LLMs
```

---

## Flujo de Trabajo

### Fase 1: Recolección de Datos
1. Cliente comparte accesos a Kommo CRM
2. Extraer etapas y pipelines vía API
3. Extraer campos personalizados vía API
4. Cliente exporta JSON de bots activos
5. Cliente toma capturas de activadores de bots

### Fase 2: Análisis
1. Mapear flujo completo de cada bot
2. Documentar activadores y condiciones
3. Identificar dependencias entre bots
4. Detectar cuellos de botella o redundancias

### Fase 3: Documentación y Mejoras
1. Generar documentación de flujos
2. Proponer mejoras específicas
3. Crear plan de acción con prioridades y tiempos

---

## Entregables
- Documentación completa de flujos de bots
- Mapa de activadores y condiciones
- Reporte de campos personalizados y su uso
- Propuestas de mejora priorizadas
- Plan de acción ejecutable
