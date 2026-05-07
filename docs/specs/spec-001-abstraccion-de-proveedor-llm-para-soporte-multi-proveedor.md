# SPEC-001: Abstracción de Proveedor LLM para Soporte Multi-Proveedor

<!-- Review guide: checklists/spec-review-checklist.md -->

```yaml
---
id: SPEC-001
title: "Abstracción de Proveedor LLM para Soporte Multi-Proveedor"
iteration: 1
status: draft
related_adrs:
  - ADR-001
date: 2026-05-07
author: "Nicolás"
tags:
  - "backend"
  - "llm-integration"
  - "architecture"
---
```

---

## Overview

### Objective

Esta especificación define la arquitectura y la implementación de una capa de abstracción para proveedores de LLM, permitiendo al sistema CrewAI cambiar entre múltiples proveedores (Groq, Ollama Cloud, etc.) sin afectar la lógica de los agentes. El objetivo es facilitar la migración a Ollama Cloud con Deepseek-v3.1 mientras se mantiene compatibilidad con otros proveedores y se simplifica el testing.

### Scope

- Definición de interfaz `LLMProvider` abstracta con métodos estándar
- Implementación de `OllamaCloudProvider` para Ollama Cloud (wss://api.ollama.ai)
- Mantenimiento de `GroqProvider` como proveedor alternativo
- Configuración centralizada de credenciales via variables de entorno
- Inyección de dependencias en agentes CrewAI
- Logging y observabilidad de cambios de proveedor
- Tests unitarios para cada proveedor

### Out of Scope

- Cambios en la lógica de tareas o agentes (fuera de inyección de dependencias)
- Optimización de prompts específicos por proveedor (será en siguiente iteración)
- Benchmark comparativo de modelos (se hará como análisis post-implementación)
- Soporte para proveedores adicionales (Azure OpenAI, Anthropic, etc.) - se agregarán después

---

## Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────────┐
│                    CrewAI Agents                         │
│  ┌──────────────────┐  ┌──────────────────┐             │
│  │ Market Researcher │  │ Financial Analyst │ Investment │
│  └──────────────────┘  └──────────────────┘  Strategist │
└──────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                  LLMProvider (Interface)                 │
│                                                          │
│  + inference(prompt, **kwargs) → str                    │
│  + supports_tool_use() → bool                           │
│  + get_config() → dict                                  │
└─────────────────────────────────────────────────────────┘
        ↑                      ↑
        │                      │
┌───────────────┐      ┌──────────────────┐
│ GroqProvider  │      │OllamaCloudProvider│
│               │      │                  │
│ - API Key     │      │ - WebSocket URL  │
│ - Model ID    │      │ - Username/Pwd   │
│ - HTTP REST   │      │ - WS Protocol    │
└───────────────┘      └──────────────────┘
```

### Data Flow

1. **Inicialización (startup)**:
   - Leer variables de entorno: `LLM_PROVIDER`, `OLLAMA_*`, `GROQ_*`
   - Instanciar el proveedor configurado
   - Inyectar en los agentes via constructor

2. **Inferencia (runtime)**:
   - Agente llama a `llm_provider.inference(prompt)`
   - Proveedor ejecuta lógica específica (HTTP/WebSocket)
   - Respuesta se retorna al agente
   - Logging automático de tokens y latencia

3. **Cambio de proveedor**:
   - Actualizar variable de entorno `LLM_PROVIDER`
   - Reiniciar aplicación
   - Nueva instancia del proveedor se crea automáticamente

---

## Requirements

### Functional Requirements

1. El sistema debe exponer una interfaz `LLMProvider` con método `inference(prompt: str, **kwargs) -> str`
2. El sistema debe soportar `OllamaCloudProvider` con autenticación via usuario/contraseña
3. El sistema debe mantener `GroqProvider` funcional sin cambios en la API
4. El sistema debe leer la configuración del proveedor desde variables de entorno
5. El sistema debe inyectar el proveedor en todos los agentes CrewAI
6. El sistema debe loguear el nombre del proveedor y modelo utilizado en cada inferencia
7. El sistema debe permitir cambiar de proveedor en runtime (via env vars) sin modificar código
8. El sistema debe soportar parámetros específicos de cada proveedor (temperatura, top_p, etc.)

### Non-Functional Requirements

| Categoría | Requisito | Criterio Medible |
|-----------|-----------|------------------|
| Performance | Overhead de abstracción debe ser mínimo | < 10ms de latencia adicional |
| Compatibilidad | Cambio de proveedor no debe romper agentes existentes | 100% de tests pasan |
| Testabilidad | Fácil crear mocks de LLMProvider | Tests unitarios para cada proveedor |
| Mantenibilidad | Código limpio y documentado | Docstrings en interfaces y métodos |
| Observabilidad | Visible qué proveedor se está usando | Logs en INFO level |
| Seguridad | Credenciales no expuestas en logs | Mascarar API keys en output |

---

## Acceptance Criteria

**AC-1: Interfaz LLMProvider definida**

- Given que desarrollamos una abstracción de proveedor
- When se define la clase abstracta `LLMProvider`
- Then la interfaz incluye métodos: `inference()`, `supports_tool_use()`, `get_config()`, `validate_credentials()`

**AC-2: OllamaCloudProvider implementado**

- Given que queremos usar Ollama Cloud
- When se implementa `OllamaCloudProvider` con conexión WebSocket
- Then acepta `OLLAMA_USERNAME`, `OLLAMA_PASSWORD`, `OLLAMA_MODEL` desde env vars

**AC-3: Groq Provider mantiene compatibilidad**

- Given que Groq es el proveedor actual
- When se refactoriza a usar la interfaz LLMProvider
- Then todos los tests existentes siguen pasando sin cambios

**AC-4: Inyección de dependencias en agentes**

- Given que tenemos 3 agentes (Researcher, Analyst, Strategist)
- When se refactorizan para recibir `LLMProvider` via constructor
- Then los agentes no importan providers específicos, solo la interfaz

**AC-5: Configuración centralizada**

- Given que queremos cambiar de proveedor sin recompilar
- When variables de entorno se actualizan
- Then al reiniciar la app, se usa el nuevo proveedor sin cambios de código

**AC-6: Logging de decisiones**

- Given que cada inferencia usa un proveedor
- When se ejecuta una inferencia
- Then aparece un log: `[LLM] Provider: {proveedor}, Model: {modelo}, Tokens: {count}, Latencia: {ms}ms`

**AC-7: Manejo de errores**

- Given que Ollama Cloud no está disponible
- When se intenta hacer una inferencia
- Then se lanza una excepción descriptiva con opción de fallback a Groq (configurable)

**AC-8: Tests para cada proveedor**

- Given que tenemos múltiples proveedores
- When se escribe test suite
- Then existe un test para cada proveedor validando: autenticación, inferencia, manejo de errores

---

## Dependencies

### Internal

| Dependencia | Tipo | Notas |
|-------------|------|-------|
| `backend/app/crew/agents.py` | required | Agentes que usarán LLMProvider |
| `backend/app/config.py` | required | Lectura de variables de entorno |
| `backend/app/services/langfuse_client.py` | optional | Logging de trazas a LangFuse |

### External

| Dependencia | Versión | Notas |
|-------------|---------|-------|
| `groq` | >=0.4.0 | Cliente de Groq API (existente) |
| `ollama` | >=0.1.0 | Cliente de Ollama Cloud (nueva) |
| `aiohttp` | >=3.9.0 | Para WebSocket en Ollama Cloud |
| `python-dotenv` | >=1.0.0 | Lectura de .env (existente) |

---

## Implementation Plan

### Fase 1: Diseño e Interfaces (Tiempo estimado: 4h)

- [ ] Crear `backend/app/llm/provider.py` con clase abstracta `LLMProvider`
- [ ] Definir métodos: `inference()`, `supports_tool_use()`, `get_config()`, `validate_credentials()`
- [ ] Crear excepciones personalizadas: `LLMProviderError`, `LLMAuthenticationError`
- [ ] Documentar interfaz en docstrings

### Fase 2: Implementación de Proveedores (Tiempo estimado: 8h)

- [ ] Crear `backend/app/llm/groq_provider.py` - refactorizar client Groq
- [ ] Crear `backend/app/llm/ollama_cloud_provider.py` - nuevo cliente Ollama Cloud
- [ ] Agregar validación de credenciales en cada proveedor
- [ ] Agregar logging estructurado de inferencias
- [ ] Implementar manejo de errores y retries

### Fase 3: Inyección de Dependencias (Tiempo estimado: 6h)

- [ ] Refactorizar `agents.py` para recibir `LLMProvider` en constructores
- [ ] Actualizar `tasks.py` para usar el proveedor inyectado
- [ ] Crear factory para instanciar el proveedor correcto basado en env vars
- [ ] Actualizar `main.py` para inicializar y pasar proveedor a agents

### Fase 4: Testing (Tiempo estimado: 8h)

- [ ] Tests unitarios para `GroqProvider`
- [ ] Tests unitarios para `OllamaCloudProvider` (con mocks de WebSocket)
- [ ] Tests de integración completos
- [ ] Tests de cambio de proveedor en runtime

### Fase 5: Documentación y Deploy (Tiempo estimado: 4h)

- [ ] Actualizar README.md con instrucciones de configuración
- [ ] Documentar variables de entorno necesarias
- [ ] Crear migration guide de Groq → Ollama Cloud
- [ ] Actualizar docker-compose.yml si es necesario

---

## Open Questions

| # | Pregunta | Owner | Fecha Destino | Resolución |
|---|----------|-------|-------------|-----------|
| 1 | ¿Implementar retry automático con fallback entre proveedores? | Nicolás | 2026-05-15 | Open |
| 2 | ¿Versión específica de ollama-python-client a usar? | Nicolás | 2026-05-10 | Open |
| 3 | ¿Implementar caché de respuestas entre proveedores? | Nicolás | 2026-05-20 | Open |
| 4 | ¿Soporte para streaming de respuestas? | Nicolás | 2026-05-15 | Open |

---

## Revision History

| Iteración | Fecha | Autor | Resumen de Cambios |
|-----------|-------|-------|-------------------|
| 1 | 2026-05-07 | Nicolás | Draft inicial |
