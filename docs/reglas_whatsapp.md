# Reglas de WhatsApp Business API - Guía para Kommo

## La Regla de las 24 Horas

### ¿Qué es?
WhatsApp Business API tiene una regla estricta: **solo puedes enviar mensajes de formato libre (free-form) dentro de las 24 horas posteriores al último mensaje del cliente.** Después de esas 24 horas, solo puedes usar **plantillas de mensaje aprobadas** (HSM - Highly Structured Messages).

### Ventana de conversación
```
Cliente envía mensaje → Se abre ventana de 24h
    ↓
[0-24 horas]: Puedes enviar mensajes libres (texto, imágenes, documentos, etc.)
    ↓
[Después de 24h]: SOLO plantillas aprobadas
    ↓
Cliente responde ��� Se REINICIA la ventana de 24h
```

### Ventana especial de 72 horas
Cuando un cliente contacta al negocio a través de **anuncios de WhatsApp** o botones de páginas de **Facebook/Instagram**, se abre una ventana extendida de **72 horas**. Sin embargo, el negocio debe responder dentro de las **primeras 24 horas** para aprovecharla.

### Tipos de conversaciones y costos (actualizado julio 2025)

| Tipo | Iniciado por | Costo dentro de 24h | Costo fuera de 24h |
|------|-------------|---------------------|---------------------|
| **Service** | Cliente | **Gratis** | N/A |
| **Utility** | Negocio (plantilla) | **Gratis** | Pago por mensaje |
| **Marketing** | Negocio (plantilla) | **Pago siempre** | Pago por mensaje |
| **Authentication** | Negocio (plantilla) | **Pago siempre** | Pago por mensaje |

> **Novedad:** Los mensajes regulares dentro de la ventana de 24h y las plantillas Utility dentro de la ventana son **gratuitos**. Las plantillas de Authentication **no están disponibles en Kommo**.

---

## Plantillas de WhatsApp (Message Templates)

### ¿Qué son?
Son mensajes **pre-aprobados por Meta (WhatsApp)** que puedes enviar fuera de la ventana de 24 horas. Se crean y aprueban en la plataforma del proveedor de WhatsApp Business API.

### Categorías de plantillas

#### 1. Marketing
- Promociones, ofertas, lanzamientos
- Ejemplo: "¡Hola {{1}}! Tenemos un 20% de descuento en tu próxima compra. Visítanos en {{2}}"
- Requieren opt-in explícito del cliente

#### 2. Utility (Transaccionales)
- Actualizaciones de pedido, confirmaciones, recordatorios
- Ejemplo: "Hola {{1}}, tu pedido #{{2}} ha sido enviado. Tracking: {{3}}"
- Se aprueban más fácilmente

#### 3. Authentication
- Códigos OTP, verificación de cuenta
- Ejemplo: "Tu código de verificación es {{1}}. No lo compartas con nadie."
- Aprobación más rápida

### Formato de plantillas
```
Hola {{1}},

Te confirmamos tu cita para el {{2}} a las {{3}}.

Por favor confirma respondiendo "SÍ" o "NO".

Gracias,
{{4}}
```

- `{{1}}`, `{{2}}`, etc. son **variables** que se reemplazan dinámicamente
- Las variables pueden ser: nombre, fecha, número de pedido, etc.
- Máximo **1024 caracteres** por plantilla
- Se pueden incluir **botones** (máximo 3):
  - Botones de respuesta rápida
  - Botones de URL
  - Botones de llamada

### Proceso de aprobación
1. Crear plantilla en el panel del proveedor WABA
2. Meta revisa (puede tomar 1-48 horas)
3. Estados: `Approved`, `Rejected`, `Pending`
4. Si es rechazada, ajustar y reenviar

### Razones comunes de rechazo
- Contenido que viola políticas de WhatsApp
- Solicitud de información sensible (contraseñas, datos bancarios)
- Plantilla demasiado genérica o ambigua
- Gramática incorrecta o formato confuso
- Contenido que amenaza o presiona al usuario

---

## Implicaciones para los Bots de Kommo

### Escenario 1: Bot responde dentro de 24h ✅
```
Cliente escribe → Bot responde inmediatamente
```
- Se puede enviar cualquier mensaje libre
- No hay restricción de formato

### Escenario 2: Bot de seguimiento después de 24h ⚠️
```
Cliente escribe → ... pasan más de 24h ... → Bot intenta enviar seguimiento
```
- **FALLA** si intenta enviar mensaje libre
- **FUNCIONA** si usa una plantilla aprobada
- El bot debe detectar si está dentro o fuera de la ventana

### Escenario 3: Bot de recordatorio/reactivación 📋
```
Lead inactivo → Bot envía plantilla de reactivación
```
- Requiere plantilla aprobada de tipo Marketing
- Debe tener opt-in del contacto
- Cuidado con los límites de envío

### Cómo configurar en Kommo
En el nodo `send_message` del bot, cuando se está fuera de la ventana de 24h:
- Seleccionar **"Usar plantilla"** en vez de mensaje libre
- Elegir la plantilla aprobada correspondiente
- Mapear las variables de la plantilla con datos del lead/contacto

---

## Mejores Prácticas

### 1. Diseño de bots con consciencia de ventana
- **Respuestas inmediatas:** Usar mensajes libres (dentro de 24h)
- **Seguimientos programados:** Siempre usar plantillas
- **Reactivaciones:** Plantillas de marketing con opt-in

### 2. Manejar fallos de envío
```
[Enviar mensaje] → ¿Falló?
    → Sí → [Agregar nota: "Envío fallido - fuera de ventana 24h"]
           [Crear tarea: "Contactar manualmente"]
    → No → [Continuar flujo]
```

### 3. Optimizar el uso de la ventana
- Cuando el cliente escriba, aprovechar para enviar toda la info necesaria
- No desperdiciar la ventana con mensajes innecesarios
- Agrupar información en menos mensajes

### 4. Etiquetas para control de ventana
- `ventana_abierta` → Se agrega al recibir mensaje del cliente
- `ventana_cerrada` → Se agrega después de 24h sin respuesta
- Usar estas etiquetas como condiciones en los bots

### 5. Plantillas que invitan a responder
Diseñar plantillas que hagan preguntas para que el cliente responda y se reabra la ventana:
```
Hola {{1}}, ¿sigues interesado en {{2}}? Responde SÍ para más info.
```

---

## Límites de Envío de Mensajes

### Tiers de WhatsApp Business
| Tier | Mensajes/día | Requisito |
|------|-------------|-----------|
| Tier 1 | 1,000 | Cuenta nueva |
| Tier 2 | 10,000 | Buen historial de calidad |
| Tier 3 | 100,000 | Buen historial continuado |
| Unlimited | Sin límite | Excelente calidad sostenida |

### Calidad de la cuenta
- **Verde:** Buena calidad, puede escalar tier
- **Amarillo:** Calidad media, riesgo de bajar
- **Rojo:** Mala calidad, restricciones activas

### Factores que afectan la calidad
- Reportes de spam de los contactos
- Bloqueos por parte de los contactos
- Tasa de lectura baja
- Contenido de baja calidad
