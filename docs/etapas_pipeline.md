# Etapas y Pipelines

> Este documento se completará con los datos extraídos de la API de Kommo.

## Pipelines del CRM

### Pipeline 1: [Nombre]

| # | Etapa | ID | Color | Tipo |
|---|-------|----|-------|------|
| 1 | _Pendiente_ | | | |

**Descripción del flujo:**
_Descripción de cómo un lead avanza por este pipeline_

---

## Notas
- Las etapas se extraen con `GET /api/v4/leads/pipelines`
- Cada pipeline tiene etapas ordenadas por posición
- Los tipos especiales incluyen: "incoming_leads" (sin clasificar) y etapas de cierre (ganado/perdido)
