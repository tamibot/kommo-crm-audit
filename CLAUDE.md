# Instrucciones para Claude - Auditoría Kommo CRM

## Contexto
Este proyecto es una auditoría del CRM Kommo de un cliente. El objetivo es documentar todos los flujos de bots, sus activadores, etapas del pipeline, campos personalizados, y generar mejoras + plan de acción.

## API de Kommo
- Base URL: `https://{subdomain}.kommo.com/api/v4/`
- Auth: Bearer Token (OAuth 2.0)
- Documentación oficial: https://www.kommo.com/developers/content/api/

### Endpoints principales
- `GET /api/v4/leads/pipelines` - Pipelines y etapas
- `GET /api/v4/leads/pipelines/{id}/statuses` - Etapas de un pipeline
- `GET /api/v4/leads/custom_fields` - Campos personalizados de leads
- `GET /api/v4/contacts/custom_fields` - Campos personalizados de contactos
- `GET /api/v4/companies/custom_fields` - Campos personalizados de empresas

## Convenciones
- Toda la documentación en español
- Los JSON crudos van en `data/`
- La documentación generada va en `docs/`
- Las credenciales NUNCA se commitean (usar .env)
- Los scripts van en `scripts/`

## Al analizar bots
1. Identificar el nombre y propósito de cada bot
2. Documentar el activador (trigger) exacto
3. Mapear cada paso/nodo del bot
4. Identificar variables y campos que usa
5. Detectar condiciones y bifurcaciones
6. Anotar integraciones externas (WhatsApp, email, etc.)

## Al proponer mejoras
- Basarse en datos concretos del análisis
- Priorizar por impacto vs esfuerzo
- Incluir métricas esperadas cuando sea posible
- Considerar la capacidad técnica del equipo del cliente
