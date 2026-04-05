# Guía Completa de Credenciales - Kommo CRM

## Información Requerida del Cliente

### 1. URL de acceso al CRM
El cliente debe proporcionar su **link directo de Kommo**:
```
https://SUBDOMINIO.kommo.com
```
> Ejemplo: `https://miempresa.kommo.com`

### 2. Credenciales de acceso
- **Email** de la cuenta con permisos de administrador
- **Contraseña** de la cuenta
- Verificar que la cuenta tenga **rol de administrador** (necesario para acceder a configuraciones, bots y API)

---

## Cómo Obtener el Token de API

### Hay 2 opciones:

---

### OPCIÓN A: Long-Lived Token (MÁS FÁCIL - Recomendado para auditoría)

Las integraciones **privadas** permiten generar un token de larga duración (de 1 día hasta 5 años) sin necesidad de flujo OAuth.

1. Iniciar sesión en `https://SUBDOMINIO.kommo.com` como **administrador**
2. Ir a **Configuración** → **Integraciones** → **+ Crear integración**
3. Nombre: `Auditoría CRM`, marcar todos los permisos
4. Ir a la pestaña **"Keys and scopes"** (Claves y alcances)
5. Generar un **Long-lived token** con expiración de al menos **30 días**
6. **COPIAR INMEDIATAMENTE** → el token se muestra **una sola vez**
7. Pegar en `credentials/.env` como `KOMMO_ACCESS_TOKEN`

> ⚠️ **IMPORTANTE:** Este token se muestra una única vez al generarlo. Si se pierde, hay que generar uno nuevo. No tiene mecanismo de refresh — al expirar, se genera otro.

---

### OPCIÓN B: OAuth 2.0 (Token de 24h con refresh)

#### Paso 1: Crear integración
1. Iniciar sesión en `https://SUBDOMINIO.kommo.com`
2. Ir a **Configuración** (ícono de engranaje) → **Integraciones**
3. Hacer clic en **"+ Crear integración"** (requiere rol de admin)

#### Paso 2: Configurar la integración
1. Nombre: `Auditoría CRM`
2. **Redirect URI**: `https://localhost`
3. Marcar los permisos necesarios:
   - ✅ Acceso a leads/transacciones
   - ✅ Acceso a contactos
   - ✅ Acceso a empresas
   - ✅ Acceso a catálogos
   - ✅ Acceso a tareas y eventos
4. Hacer clic en **"Guardar"**

#### Paso 3: Obtener las credenciales
Una vez creada la integración, Kommo mostrará:
- **Integration ID** (Client ID) → Copiar al `.env` como `KOMMO_CLIENT_ID`
- **Secret Key** (Client Secret) → Copiar al `.env` como `KOMMO_CLIENT_SECRET`
- **Código de autorización** → Se usa UNA SOLA VEZ (expira en **20 minutos**)

#### Paso 4: Obtener el Access Token
Ejecutar este request para intercambiar el código de autorización por tokens:

```bash
curl -X POST https://SUBDOMINIO.kommo.com/oauth2/access_token \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": "TU_CLIENT_ID",
    "client_secret": "TU_CLIENT_SECRET",
    "grant_type": "authorization_code",
    "code": "TU_CODIGO_AUTORIZACION",
    "redirect_uri": "https://localhost"
  }'
```

**Respuesta esperada:**
```json
{
  "token_type": "Bearer",
  "expires_in": 86400,
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiIs...",
  "refresh_token": "def50200ae2b1dca14bc1aa..."
}
```

- Copiar `access_token` → `.env` como `KOMMO_ACCESS_TOKEN`
- Copiar `refresh_token` → `.env` como `KOMMO_REFRESH_TOKEN`

**Tiempos de vida:**
| Token | Duración |
|-------|----------|
| Access token | **24 horas** |
| Refresh token | **3 meses** (se revoca si no se usa) |
| Código de autorización | **20 minutos** |

#### Paso 5: Renovar el token (cuando expire)
Los access tokens de OAuth **expiran cada 24 horas**. Para renovar:

```bash
curl -X POST https://SUBDOMINIO.kommo.com/oauth2/access_token \
  -H "Content-Type: application/json" \
  -d '{
    "client_id": "TU_CLIENT_ID",
    "client_secret": "TU_CLIENT_SECRET",
    "grant_type": "refresh_token",
    "refresh_token": "TU_REFRESH_TOKEN",
    "redirect_uri": "https://localhost"
  }'
```

> **IMPORTANTE:** Cada vez que se usa el refresh_token, se genera uno nuevo. El anterior queda invalidado. Siempre actualizar el `.env` con el nuevo refresh_token.

---

## Validación del Token

### Test rápido de conectividad
Ejecutar para verificar que el token funciona:

```bash
curl -s -o /dev/null -w "%{http_code}" \
  https://SUBDOMINIO.kommo.com/api/v4/account \
  -H "Authorization: Bearer TU_ACCESS_TOKEN"
```

**Códigos de respuesta:**
| Código | Significado | Acción |
|--------|------------|--------|
| `200`  | Token válido | Todo OK, continuar |
| `401`  | Token expirado o inválido | Renovar con refresh_token |
| `403`  | Sin permisos suficientes | Verificar permisos de la integración |
| `429`  | Rate limit excedido | Esperar y reintentar (máx 7 req/seg) |

### Test completo con el script
```bash
cd scripts/
python kommo_api.py --validate
```

Este comando verifica:
1. ✅ Conexión al subdominio
2. ✅ Token válido
3. ✅ Permisos de lectura en leads
4. ✅ Permisos de lectura en contactos
5. ✅ Permisos de lectura en campos personalizados
6. ✅ Permisos de lectura en pipelines

---

## Rate Limits de Kommo API
- **Máximo 7 requests por segundo**
- Los scripts incluyen throttling automático
- Si se recibe error `429`, esperar 1 segundo y reintentar

---

## Estructura del archivo .env

```env
# === CONEXIÓN ===
KOMMO_SUBDOMAIN=miempresa          # Sin .kommo.com

# === OAUTH 2.0 ===
KOMMO_CLIENT_ID=abc123...
KOMMO_CLIENT_SECRET=xyz789...
KOMMO_ACCESS_TOKEN=eyJ0eXAiOiJKV1Q...
KOMMO_REFRESH_TOKEN=def50200ae2b1d...
KOMMO_REDIRECT_URI=https://localhost

# === CREDENCIALES DIRECTAS (alternativa) ===
KOMMO_USER_EMAIL=admin@empresa.com
KOMMO_USER_PASSWORD=

# === POSTGRESQL (para almacenamiento) ===
PG_HOST=localhost
PG_PORT=5432
PG_DATABASE=kommo_audit
PG_USER=auditor
PG_PASSWORD=
```

---

## Checklist para el Cliente

- [ ] Proporcionar URL del CRM (`https://SUBDOMINIO.kommo.com`)
- [ ] Proporcionar email y contraseña de administrador
- [ ] Crear integración privada en Kommo (o dar acceso para crearla)
- [ ] Compartir Client ID y Client Secret
- [ ] Compartir código de autorización (primera vez)
- [ ] Exportar JSON de todos los bots activos (ver guía en docs/)
- [ ] Tomar capturas de pantalla de los activadores de cada bot
- [ ] Informar sobre planes de WhatsApp/mensajería activos
- [ ] Compartir información sobre planes futuros del CRM

## Seguridad
- **NUNCA** compartir credenciales por canales no seguros (email, chat público)
- Usar canales cifrados (Signal, WhatsApp con mensajes temporales, 1Password compartido)
- El archivo `.env` está en `.gitignore` y **NO** se sube al repositorio
- Al terminar la auditoría, **eliminar la integración** creada en Kommo
