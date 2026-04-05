# Instrucciones para Claude - Auditoría Kommo CRM

## Contexto
Este proyecto es una auditoría del CRM Kommo de un cliente. El objetivo es documentar todos los flujos de bots, sus activadores, etapas del pipeline, campos personalizados, detectar errores, generar mejoras y un plan de acción. El entregable principal es un PDF profesional.

## API de Kommo
- Base URL: `https://{subdomain}.kommo.com/api/v4/`
- Auth: Bearer Token (OAuth 2.0)
- Rate Limit: 7 req/seg
- Tokens expiran cada 24h → renovar con refresh_token
- Documentación oficial: https://www.kommo.com/developers/content/api/

### Endpoints principales
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v4/leads/pipelines` | Pipelines y etapas |
| GET | `/api/v4/leads/pipelines/{id}/statuses` | Etapas de un pipeline |
| GET | `/api/v4/leads/custom_fields` | Campos personalizados de leads |
| GET | `/api/v4/contacts/custom_fields` | Campos personalizados de contactos |
| GET | `/api/v4/companies/custom_fields` | Campos personalizados de empresas |
| POST | `/api/v4/leads/custom_fields` | Crear campos personalizados |
| POST | `/api/v4/leads/pipelines/{id}/statuses` | Crear nuevas etapas |
| GET | `/api/v4/account` | Info de la cuenta |
| POST | `/oauth2/access_token` | Obtener/renovar token |

### Estructura de respuesta de pipelines
```json
{
  "_embedded": {
    "pipelines": [
      {
        "id": 123,
        "name": "Ventas",
        "sort": 1,
        "is_main": true,
        "_embedded": {
          "statuses": [
            {"id": 456, "name": "Nuevo", "sort": 1, "color": "#...", "type": 0}
          ]
        }
      }
    ]
  }
}
```

### Estructura de campos personalizados
```json
{
  "_embedded": {
    "custom_fields": [
      {
        "id": 789,
        "name": "Fuente",
        "type": "select",
        "enums": [{"value": "Web", "sort": 1}],
        "is_required": false
      }
    ]
  }
}
```

## Estructura JSON de Salesbots
Los bots exportados tienen handlers clave:
- `send_message` → Enviar mensaje (respeta regla 24h WhatsApp)
- `waits` → Esperar evento (mensaje, timer, cambio de etapa)
- `action` → Acciones: `change_status`, `set_custom_fields`, `add_tag`, `remove_tag`, `add_note`, `create_task`, `set_responsible`
- `distribution` → Round robin, random, weighted
- `start` → Iniciar otro bot (CUIDADO: detener el actual primero)
- `condition` → Bifurcación condicional
- `webhook` → Llamar URL externa
- `goto` → Ir a otro paso
- `_start` / `_stop` → Inicio y fin del bot

## Almacenamiento
- PostgreSQL para datos estructurados (schema en `scripts/schema.sql`)
- JSON crudos en `data/`
- Documentación en `docs/`
- PDF final generado con `scripts/generar_pdf.py`

## Convenciones
- Toda la documentación en **español**
- Diagramas de flujo en **Mermaid**
- Los JSON crudos van en `data/`
- La documentación generada va en `docs/`
- Las credenciales NUNCA se commitean (usar .env)
- Los scripts van en `scripts/`

## Al analizar bots
1. Identificar el nombre y propósito de cada bot
2. Documentar el activador (trigger) exacto
3. Mapear cada paso/nodo del bot generando diagrama Mermaid
4. Identificar variables y campos que usa (resolverlos con nombres reales de la DB)
5. Detectar condiciones y bifurcaciones
6. Anotar integraciones externas (WhatsApp, email, etc.)
7. Verificar que el bot se detiene antes de iniciar otro
8. Verificar manejo de errores en send_message
9. Verificar timeouts en esperas de mensaje

## Al proponer mejoras
- Basarse en datos concretos del análisis y la DB
- Priorizar por impacto vs esfuerzo (P1-P4)
- Incluir métricas esperadas cuando sea posible
- Considerar la capacidad técnica del equipo del cliente
- Detallar paso a paso cómo crear bots nuevos propuestos
- Incluir diagramas Mermaid de bots propuestos
- Especificar plantillas de WhatsApp necesarias
- Indicar campos y etapas nuevas que se deben crear

## Reglas WhatsApp importantes
- Ventana de 24h: mensajes libres solo dentro de 24h del último mensaje del cliente
- Fuera de 24h: solo plantillas aprobadas por Meta
- Plantillas tardan 1-48h en ser aprobadas
- Categorías: Marketing, Utility, Authentication
- Ver docs/reglas_whatsapp.md para detalles completos
