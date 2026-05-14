# Migration Guide: Groq → Ollama Cloud

Este guía paso a paso te ayuda a migrar de Groq API a Ollama Cloud con Deepseek-v3.1.

## Por qué migrar a Ollama Cloud

- **Modelo más potente**: Deepseek-v3.1 con 671B parámetros (vs. Groq's 8-70B)
- **Mejor razonamiento**: Análisis financiero más profundo y preciso
- **Autenticación simplificada**: Solo usuario/contraseña, sin API Keys expuestas
- **Arquitectura flexible**: Cambiar de proveedor sin modificar código de agentes

## Prerequisitos

- ✅ Cuenta en [Ollama.ai](https://ollama.ai) (gratuita)
- ✅ Acceso a la aplicación backend
- ✅ Permisos para editar variables de entorno

## Pasos de Migración

### 1. Crear Cuenta en Ollama Cloud

1. Ve a [Ollama.ai](https://ollama.ai)
2. Haz clic en "Sign Up" o "Register"
3. Completa el formulario con:
   - Email
   - Contraseña segura
   - Nombre de usuario (este será tu `OLLAMA_USERNAME`)
4. Confirma tu email

### 2. Generar Credenciales

1. Inicia sesión en tu cuenta de Ollama
2. Ve a "Settings" o "Account"
3. Busca "API Credentials" o "Authentication"
4. Genera una nueva credencial o copia tu usuario/contraseña
5. Anota:
   - `OLLAMA_USERNAME`: Tu usuario
   - `OLLAMA_PASSWORD`: Tu contraseña

### 3. Actualizar Variables de Entorno

#### Opción A: Docker Compose

Edita el archivo `.env` en la raíz del proyecto:

```bash
# Cambiar de:
LLM_PROVIDER=groq
GROQ_API_KEY=gsk-xxxxx

# A:
LLM_PROVIDER=ollama-cloud
OLLAMA_USERNAME=your-username
OLLAMA_PASSWORD=your-password
OLLAMA_MODEL=deepseek-v3.1:671b
```

#### Opción B: Desarrollo Local (uvicorn)

```bash
cd backend
export LLM_PROVIDER=ollama-cloud
export OLLAMA_USERNAME=your-username
export OLLAMA_PASSWORD=your-password
export OLLAMA_MODEL=deepseek-v3.1:671b
uv run uvicorn app.main:app --reload
```

#### Opción C: Docker Compose con archivos específicos

```bash
docker compose -f docker-compose.yml -f docker-compose.ollama.yml up -d
```

(Si tienes un archivo `docker-compose.ollama.yml` configurado)

### 4. Reiniciar la Aplicación

#### Si usas Docker Compose:

```bash
# Opción 1: Reiniciar solo backend
docker compose restart backend

# Opción 2: Reiniciar todo el stack
docker compose down
docker compose up -d

# Verificar logs
docker compose logs -f backend
```

#### Si usas uvicorn local:

```bash
# Ctrl+C para detener el servidor actual
# Luego:
uv run uvicorn app.main:app --reload
```

### 5. Verificar la Migración

Usa el endpoint `/health` para confirmar que Ollama Cloud está listo:

```bash
curl http://localhost:8000/health
```

Respuesta esperada:

```json
{
  "status": "healthy",
  "llm_provider": "ollama-cloud",
  "model": "deepseek-v3.1:671b"
}
```

### 6. Probar el Análisis

1. Abre el frontend: http://localhost:8080
2. Haz una consulta de inversión:
   ```
   Analiza Apple (AAPL). ¿Debería comprar?
   ```
3. Verifica en los logs que usa Ollama Cloud:
   ```
   [LLM] Provider: ollama-cloud, Model: deepseek-v3.1:671b
   ```

### 7. Monitorear en LangFuse (Opcional)

Si tienes LangFuse configurado:

1. Abre http://localhost:3000 (o tu instancia de LangFuse)
2. Verifica que las trazas muestren `ollama-cloud` como provider
3. Compara tokens y latencia con ejecuciones anteriores

## Troubleshooting

### ❌ Error: "OLLAMA_USERNAME and/or OLLAMA_PASSWORD not found"

**Causa**: Variables de entorno no configuradas.

**Solución**:
1. Verifica que `.env` tiene las credenciales
2. En Docker: Reinicia con `docker compose restart backend`
3. En uvicorn: Re-export las variables y reinicia

```bash
export OLLAMA_USERNAME=your-user
export OLLAMA_PASSWORD=your-pass
uv run uvicorn app.main:app --reload
```

### ❌ Error: "LLM provider error... WebSocket timeout"

**Causa**: Ollama Cloud no está respondiendo o las credenciales son inválidas.

**Solución**:
1. Verifica tus credenciales en [Ollama.ai](https://ollama.ai)
2. Confirma que tienes internet
3. Prueba conectar manualmente:
   ```bash
   curl -X POST https://api.ollama.ai/v1/messages \
     -H "Authorization: Bearer $(echo -n 'user:pass' | base64)" \
     -d '{"prompt": "test"}'
   ```
4. Si aún no funciona, vuelve a Groq temporalmente (rollback)

### ❌ Error: "Unknown LLM provider: ollama-cloud"

**Causa**: Nombre de proveedor incorrecto.

**Solución**:
1. Verifica que `LLM_PROVIDER=ollama-cloud` (no `ollama` ni `ollama_cloud`)
2. Revisa la ortografía exacta (es sensible a mayúsculas)

### ❌ Respuestas muy lentas

**Causa**: Deepseek-v3.1 es más grande, por lo que puede ser más lento que Groq.

**Nota**: Es normal tener latencia mayor (30-120s) vs. Groq (5-15s). La calidad compensa.

**Opciones**:
1. Espera a que se optimice
2. Vuelve a Groq si necesitas velocidad
3. Contacta a Ollama si hay problemas persistentes

## Rollback a Groq

Si necesitas volver a Groq:

1. Edita `.env`:
   ```bash
   LLM_PROVIDER=groq
   GROQ_API_KEY=gsk-xxxxx
   ```

2. Reinicia:
   ```bash
   docker compose restart backend
   ```

3. Verifica:
   ```bash
   curl http://localhost:8000/health
   # Debe mostrar: "llm_provider": "groq"
   ```

## Comparación: Groq vs. Ollama Cloud

| Característica | Groq | Ollama Cloud |
|---|---|---|
| **Modelos principales** | Llama 3.1 (8B-70B) | Deepseek-v3.1 (671B) |
| **Velocidad** | Ultra-rápida (5-15s) | Moderada (30-120s) |
| **Razonamiento** | Bueno | Excelente |
| **Análisis financiero** | Adecuado | Superior |
| **Autenticación** | API Key | Usuario/Contraseña |
| **Costo** | Gratuito (con límites) | Gratuito |
| **Mantenimiento** | Sin configuración | Conecta automáticamente |

## Soporte

Si encuentras problemas durante la migración:

1. Revisa los logs: `docker compose logs backend`
2. Verifica credenciales en [Ollama.ai](https://ollama.ai)
3. Comprueba `/health` endpoint: `curl http://localhost:8000/health`
4. Intenta rollback a Groq como prueba

## Referencias

- [ADR-001: Cambiar proveedor LLM a Ollama Cloud](../docs/adrs/adr-001-cambiar-proveedor-llm-a-ollama-cloud-con-deepseek-v3-1.md)
- [SPEC-001: Abstracción de Proveedor LLM](../docs/specs/spec-001-abstraccion-de-proveedor-llm-para-soporte-multi-proveedor.md)
- [Ollama.ai](https://ollama.ai)
- [Deepseek-v3.1 Info](https://ollama.ai/library/deepseek-v3-1)
