# Credenciales

## Cómo obtener las credenciales

### Opción 1: Acceso directo
El cliente proporciona usuario y contraseña de administrador de Kommo.

### Opción 2: Token API (recomendado)
1. Ir a Kommo > Configuración > Integraciones
2. Crear una integración privada
3. Copiar el `client_id`, `client_secret` y `access_token`
4. Configurar el `redirect_uri`

## Configuración
Copiar los valores al archivo `.env` en esta carpeta.

## IMPORTANTE
- El archivo `.env` está en `.gitignore` y NO se sube al repositorio
- Nunca compartir tokens en canales no seguros
- Los tokens de Kommo expiran - usar refresh_token para renovar
