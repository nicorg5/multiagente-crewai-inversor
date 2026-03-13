# Sistema Multiagente de Inversión (CrewAI + Groq)

Este proyecto es un sistema de inteligencia financiera que utiliza tres agentes autónomos para investigar, analizar y recomendar estrategias de inversión en tiempo real. Utiliza **Groq** para una inferencia ultra-rápida y está totalmente contenerizado para un despliegue sencillo.

## Características Principales

- **Orquestación con CrewAI**: Tres agentes especializados (Investigador, Analista y Estratega).
- **Inferencia con Groq**: Uso de `llama-3.3-70b` para respuestas rápidas y precisas.
- **Observabilidad**: Integración nativa con **LangFuse** para trazabilidad de agentes.
- **Frontend Moderno**: Interfaz de chat minimalista con Glassmorphism.
- **Gestión de Entorno**: Backend gestionado con `uv`.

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


