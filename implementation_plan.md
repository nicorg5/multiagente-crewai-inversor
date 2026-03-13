# Sistema Multiagente CrewAI - Análisis de Inversiones en Tiempo Real

Sistema de inteligencia de inversión que utiliza 3 agentes especializados trabajando secuencial y paralelamente para analizar acciones del mercado y generar recomendaciones accionables.

## Arquitectura Propuesta

```mermaid
graph TB
    subgraph Frontend
        UI[Chatbot UI<br/>HTML/CSS/JS]
    end
    
    subgraph Backend
        API[FastAPI Server]
        subgraph CrewAI
            A1[Agente Investigador<br/>de Mercado]
            A2[Agente Analista<br/>Financiero]
            A3[Agente Estrategia<br/>de Inversión]
        end
        LLM[Ollama LLM]
    end
    
    subgraph Herramientas
        YF[Yahoo Finance<br/>yfinance]
        WS[Búsqueda Web<br/>SerperDev]
        SEC[SEC API]
    end
    
    subgraph Observabilidad
        LF[LangFuse<br/>Trazabilidad]
    end
    
    UI --> API
    API --> CrewAI
    A1 --> YF & WS & SEC
    A1 --> A2
    A2 --> A3
    CrewAI --> LLM
    API --> LF
```

---

## Propuesta de Estructura del Proyecto

```
sistema-multiagente-crewai/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Configuración y variables de entorno
│   │   ├── crew/
│   │   │   ├── __init__.py
│   │   │   ├── agents.py        # Definición de los 3 agentes
│   │   │   ├── tasks.py         # Definición de tareas
│   │   │   ├── crew.py          # Orquestación del crew
│   │   │   └── tools/
│   │   │       ├── __init__.py
│   │   │       ├── yahoo_finance.py    # Herramientas yfinance
│   │   │       ├── web_search.py       # Herramienta de búsqueda
│   │   │       └── sec_api.py          # Herramienta SEC EDGAR
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes.py        # Endpoints de la API
│   │   └── services/
│   │       ├── __init__.py
│   │       └── langfuse_client.py  # Integración LangFuse
│   ├── pyproject.toml
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── .env.example
├── docker-compose.yml           # Para Ollama y LangFuse
└── README.md
```

---

## Propuestas de Cambios

### 1. Configuración Base

#### [NEW] [.env.example](file:///home/nicolas/repos/sistema-multiagente-crewai/.env.example)
Variables de entorno necesarias:
- `OLLAMA_BASE_URL`: URL del servidor Ollama (default: `http://localhost:11434`)
- `OLLAMA_MODEL`: Modelo a usar (ej: `llama3.1`, `mistral`, `qwen2.5`)
- `SERPER_API_KEY`: API key para búsquedas web (opcional, usar DuckDuckGo como alternativa gratuita)
- `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`: Credenciales LangFuse

#### [NEW] [docker-compose.yml](file:///home/nicolas/repos/sistema-multiagente-crewai/docker-compose.yml)
Servicios:
- **Ollama**: Servidor de modelos locales
- **LangFuse**: Plataforma de trazabilidad (auto-hospedada)
- **PostgreSQL**: Base de datos para LangFuse

---

### 2. Backend - Agentes CrewAI

#### [NEW] [backend/app/crew/agents.py](file:///home/nicolas/repos/sistema-multiagente-crewai/backend/app/crew/agents.py)

| Agente | Rol | Objetivo | Herramientas |
|--------|-----|----------|--------------|
| **Market Research Agent** | Investigador de Mercado | Recopilar datos actuales, noticias y métricas | YahooFinanceTool, WebSearchTool, SECFilingsTool |
| **Financial Analyst Agent** | Analista Financiero | Analizar balances, tendencias y modelos de riesgo | Recibe datos del investigador |
| **Investment Strategy Agent** | Estratega de Inversión | Generar recomendaciones buy/sell/hold | Síntesis del análisis técnico y fundamental |

#### [NEW] [backend/app/crew/tools/yahoo_finance.py](file:///home/nicolas/repos/sistema-multiagente-crewai/backend/app/crew/tools/yahoo_finance.py)
Herramientas usando `yfinance`:
- `get_stock_info`: Información general del ticker
- `get_stock_history`: Histórico de precios
- `get_financial_statements`: Estados financieros
- `get_analyst_recommendations`: Recomendaciones de analistas

#### [NEW] [backend/app/crew/tools/web_search.py](file:///home/nicolas/repos/sistema-multiagente-crewai/backend/app/crew/tools/web_search.py)
Búsqueda web usando DuckDuckGo (gratuito, sin API key):
- `search_news`: Búsqueda de noticias financieras
- `search_company_info`: Información general de empresas

---

### 3. Backend - API FastAPI

#### [NEW] [backend/app/main.py](file:///home/nicolas/repos/sistema-multiagente-crewai/backend/app/main.py)
- Servidor FastAPI con CORS habilitado
- Integración con LangFuse via OpenTelemetry
- Endpoint `/api/analyze` para análisis de acciones
- Endpoint `/api/chat` para interacción conversacional
- Endpoint `/health` para verificación

---

### 4. Frontend - Chatbot

#### [NEW] [frontend/index.html](file:///home/nicolas/repos/sistema-multiagente-crewai/frontend/index.html)
Interfaz de chatbot moderna con:
- Diseño glassmorphism y modo oscuro
- Input para consultas de inversión
- Área de respuestas con formato markdown
- Indicadores de estado del análisis

---

### 5. Trazabilidad con LangFuse

#### [NEW] [backend/app/services/langfuse_client.py](file:///home/nicolas/repos/sistema-multiagente-crewai/backend/app/services/langfuse_client.py)
Integración usando OpenTelemetry + OpenInference para CrewAI:
- Trazas de cada ejecución del crew
- Métricas de tokens y costos
- Logs de decisiones de agentes

---

## User Review Required

> [!IMPORTANT]
> **Modelo Ollama**: Necesitas tener Ollama instalado con al menos un modelo descargado. ¿Cuál modelo tienes instalado? (ej: `llama3.1`, `mistral`, `qwen2.5`, etc.)

> [!IMPORTANT]
> **LangFuse**: Hay dos opciones:
> 1. **Cloud (recomendado para empezar)**: Crear cuenta gratuita en [langfuse.com](https://langfuse.com)
> 2. **Self-hosted**: Usar docker-compose incluido (requiere más recursos)
> 
> ¿Cuál prefieres?

> [!WARNING]
> **Búsqueda Web**: SerperDev requiere API key de pago. Usaré **DuckDuckGo** como alternativa gratuita. ¿Está bien o prefieres configurar una API de pago?

---

## Verificación

### Pruebas Automatizadas
```bash
# Desde el directorio backend/
cd backend
pip install -e ".[dev]"
pytest tests/ -v
```

### Pruebas Manuales

1. **Verificar Ollama está funcionando**:
   ```bash
   curl http://localhost:11434/api/tags
   # Debe mostrar los modelos instalados
   ```

2. **Iniciar el backend**:
   ```bash
   cd backend && uvicorn app.main:app --reload --port 8000
   ```

3. **Probar endpoint de análisis**:
   ```bash
   curl -X POST http://localhost:8000/api/analyze \
     -H "Content-Type: application/json" \
     -d '{"ticker": "AAPL", "question": "¿Debería invertir en Apple?"}'
   ```

4. **Abrir frontend**: Abrir `frontend/index.html` en el navegador y realizar una consulta

5. **Verificar trazas en LangFuse**: 
   - Acceder a la interfaz de LangFuse (cloud o local)
   - Verificar que aparecen las trazas del análisis
