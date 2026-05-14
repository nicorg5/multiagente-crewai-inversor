# Sistema Multiagente de Inversión (CrewAI + Multi-Provider LLM)

Este proyecto es un sistema de inteligencia financiera que utiliza tres agentes autónomos para investigar, analizar y recomendar estrategias de inversión en tiempo real. Soporta múltiples proveedores de LLM (**Groq**, **Ollama Cloud**) para máxima flexibilidad, y está totalmente contenerizado para un despliegue sencillo.

## Características Principales

- **Orquestación con CrewAI**: Tres agentes especializados (Investigador, Analista y Estratega).
- **Multi-Provider LLM**: Soporta Groq, Ollama Cloud y más (arquitectura extensible).
- **Inyección de Dependencias**: Cambiar de proveedor sin modificar código.
- **Observabilidad**: Integración nativa con **LangFuse** para trazabilidad de agentes.
- **Frontend Moderno**: Interfaz de chat minimalista con Glassmorphism.
- **Gestión de Entorno**: Backend gestionado con `uv`.
- **Herramientas Integradas**: Análisis financiero, técnico, búsqueda de noticias y datos de la SEC.

## Arquitectura de Agentes

### Tres Agentes Especializados

1. **Investigador de Mercado**: Recopila noticias, estados financieros e información de la SEC
   - Herramientas: Datos de Yahoo Finance, búsqueda de noticias, informes SEC, análisis del S&P 500

2. **Analista Financiero**: Interpreta balances, calcula métricas de valoración y analiza tendencias
   - Herramientas: Estados financieros, recomendaciones de analistas, análisis técnico, volatilidad

3. **Estratega de Inversión**: Genera recomendaciones accionables (Comprar/Vender/Mantener)
   - Herramientas: Búsqueda general, históricos de precios, análisis técnico, índice S&P 500

### Herramientas Disponibles

| Tool | Propósito |
|------|-----------|
| **Yahoo Finance** | Información de acciones, históricos, estados financieros, recomendaciones |
| **Web Search** | Búsqueda de noticias y contenido general del mercado |
| **SEC API** | Obtención de informes de la SEC (10-K, 10-Q, etc.) |
| **S&P 500 Analysis** | Análisis del índice S&P 500: cotización, rendimiento, composición sectorial |
| **Technical Analysis** | Indicadores técnicos: medias móviles, volatilidad, soporte/resistencia |

## Requisitos Previos

- **Docker & Docker Compose**: Para ejecutar el stack completo.
- **Groq API Key**: Obtén una gratis en [Groq Console](https://console.groq.com).
- **uv**: (Opcional) Para desarrollo local fuera de Docker. [Instalar uv](https://docs.astral.sh/uv/getting-started/installation/).

## Inicio Rápido con Docker

El sistema levanta automáticamente el Frontend, Backend y LangFuse.

### 1. Configurar variables de entorno
Copia el archivo `.env.example` a `.env` y añade tu `GROQ_API_KEY`:
```bash
cp .env.example .env
```

### 2. Levantar el sistema

**Opción estándar:**
```bash
docker compose up --build -d
```

**Opción sin caché (reconstrucción total):**
```bash
docker compose build --no-cache && docker compose up -d
```

Este comando levantará:
- **Frontend**: [http://localhost:8080](http://localhost:8080)
- **Backend (API)**: [http://localhost:8000](http://localhost:8000)
- **LangFuse**: [http://localhost:3000](http://localhost:3000)

## Configuración de Proveedor LLM

El sistema soporta múltiples proveedores de LLM. Por defecto usa **Groq**, pero puedes cambiar a **Ollama Cloud** editando las variables de entorno.

### Usando Groq (Default)

Groq es el proveedor por defecto. Solo necesitas tu API Key:

```bash
# En .env o como variable de entorno
LLM_PROVIDER=groq
GROQ_API_KEY=gsk-your-api-key-here
GROQ_MODEL=groq/llama-3.1-8b-instant  # Opcional, tiene valor por defecto
```

**Obtener API Key:**
1. Ve a [Groq Console](https://console.groq.com)
2. Crea una cuenta gratuita
3. Genera una API Key en "API Keys"
4. Cópiala a tu archivo `.env`

**Modelos disponibles en Groq:**
- `groq/llama-3.1-8b-instant` (default, más estable con tools)
- `groq/llama-3.3-70b-versatile` (más potente)
- `groq/openai/gpt-oss-20b` (alternativa)

### Usando Ollama Cloud (Deepseek-v3.1)

Para usar Ollama Cloud con el modelo más avanzado Deepseek-v3.1 (671B):

```bash
# En .env o como variable de entorno
LLM_PROVIDER=ollama-cloud
OLLAMA_USERNAME=your-ollama-username
OLLAMA_PASSWORD=your-ollama-password
OLLAMA_MODEL=deepseek-v3.1:671b  # Opcional, tiene valor por defecto
```

**Obtener credenciales de Ollama Cloud:**
1. Ve a [Ollama.ai](https://ollama.ai)
2. Crea una cuenta
3. Genera credenciales en tu panel
4. Cópialas a `.env`

**Ventajas de Ollama Cloud:**
- Modelo Deepseek-v3.1 con 671B parámetros (superior en razonamiento)
- Mejor análisis financiero complejo
- Autenticación sin API Keys expuestas en código
- Conexión por WebSocket (más eficiente)

### Cambiar de Proveedor

Es tan simple como cambiar `LLM_PROVIDER` en `.env`:

```bash
# Para cambiar a Ollama
LLM_PROVIDER=ollama-cloud

# Luego reinicia el backend
docker compose restart backend
# O si desarrollo local: Ctrl+C en uvicorn y vuelve a correr
```

## Desarrollo Local (Backend con uv)

Si deseas modificar el backend sin reconstruir contenedores:

### 1. Instalar dependencias
```bash
cd backend
uv sync
```

### 2. Iniciar el servidor de desarrollo
```bash
uv run uvicorn app.main:app --reload --port 8000
```

## Trazabilidad y Monitoreo

Accede a **LangFuse** en `http://localhost:3000` para auditar el razonamiento de los agentes, ver el consumo de tokens y depurar las cadenas de pensamiento del Crew.

## Cómo apagar la aplicación

Para detener todos los servicios:
```bash
docker compose down
```
Para limpiar volúmenes (base de datos de LangFuse):
```bash
docker compose down -v
```

## Ejemplo de Uso

Abre el frontend en `http://localhost:8080` y escribe una consulta de inversión:

**Entrada:**
```
Analiza Apple (AAPL) y dame una recomendación de inversión. Incluye:
- Su rendimiento vs el S&P 500
- El análisis técnico (medias móviles, volatilidad)
- Últimas noticias relevantes
```

**Proceso:**
1. El Investigador de Mercado recopila noticias, datos de la SEC e información del S&P 500
2. El Analista Financiero analiza los estados financieros y calcula indicadores técnicos
3. El Estratega de Inversión sintetiza todo y genera una recomendación final

**Salida:** Una recomendación bien fundamentada (Comprar/Vender/Mantener) con análisis detallado


