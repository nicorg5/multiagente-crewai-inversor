# Task Breakdown: Abstracción de Proveedor LLM para Soporte Multi-Proveedor

```yaml
---
source_spec: SPEC-001
date: 2026-05-07
author: "Nicolás"
total_tasks: 16
total_estimate: "30 días"
---
```

---

## Sizing Guide

| Size | Duración | Usar Cuando |
|------|----------|----------|
| XS | ~2 horas | Cambio de configuración, edición de un archivo, actualización de docs |
| S | ~4 horas | Cambio pequeño y bien entendido con criterios claros |
| M | ~1 día | Cambio moderado, uno o dos componentes, algunas incógnitas |
| L | ~2 días | Múltiples componentes, preocupación transversal, trabajo de integración |
| XL | ~3+ días | **Marcar para división.** Documentar si no se puede descomponer |

---

## Tasks

---

### TASK-001: Crear clase abstracta LLMProvider

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | S |
| Complejidad | baja |
| Sección de Spec | SPEC-001, Requisitos Funcionales (1) |
| Dependencias | Ninguna |

**Descripción:**

Crear la clase abstracta `LLMProvider` en `backend/app/llm/provider.py` que defina la interfaz estándar para todos los proveedores de LLM. La clase debe incluir métodos abstractos para inferencia, validación de capacidades y obtención de configuración. Incluir docstrings completos y tipos Python.

**Criterios de Aceptación:**
- [ ] Clase abstracta `LLMProvider` creada en `backend/app/llm/provider.py`
- [ ] Método `inference(prompt: str, **kwargs) -> str` definido
- [ ] Método `supports_tool_use() -> bool` definido
- [ ] Método `get_config() -> dict` definido
- [ ] Método `validate_credentials() -> bool` definido
- [ ] Todos los métodos tienen docstrings con ejemplos
- [ ] Tipos Python correctos usando `typing`

---

### TASK-002: Crear excepciones personalizadas

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | XS |
| Complejidad | baja |
| Sección de Spec | Arquitectura, manejo de errores |
| Dependencias | Ninguna |

**Descripción:**

Crear archivo `backend/app/llm/exceptions.py` con excepciones personalizadas para el módulo LLM: `LLMProviderError`, `LLMAuthenticationError`, `LLMInferenceError`. Cada excepción debe heredar de una clase base y incluir contexto útil para debugging.

**Criterios de Aceptación:**
- [ ] Archivo `backend/app/llm/exceptions.py` creado
- [ ] Clase base `LLMProviderError` implementada
- [ ] Excepciones `LLMAuthenticationError` y `LLMInferenceError` implementadas
- [ ] Cada excepción incluye contexto (proveedor, modelo, mensaje)

---

### TASK-003: Refactorizar GroqProvider

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | M |
| Complejidad | media |
| Sección de Spec | SPEC-001, Requisitos Funcionales (3) |
| Dependencias | TASK-001, TASK-002 |

**Descripción:**

Refactorizar la lógica existente de Groq para crear `GroqProvider` que implemente la interfaz `LLMProvider`. Mantener toda funcionalidad existente intacta. Agregar logging de inferencias con conteo de tokens y latencia. Implementar manejo robusto de errores con reintentos configurables.

**Criterios de Aceptación:**
- [ ] Clase `GroqProvider` creada en `backend/app/llm/groq_provider.py`
- [ ] Implementa todos los métodos de `LLMProvider`
- [ ] Lee `GROQ_API_KEY` y `GROQ_MODEL` desde variables de entorno
- [ ] Método `inference()` retorna string con respuesta
- [ ] Logging incluye: proveedor, modelo, tokens, latencia
- [ ] Manejo de errores con reintentos (máx 3 intentos)
- [ ] Tests unitarios pasan sin cambios (regresión)

---

### TASK-004: Implementar OllamaCloudProvider

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | L |
| Complejidad | alta |
| Sección de Spec | SPEC-001, Requisitos Funcionales (2) |
| Dependencias | TASK-001, TASK-002 |

**Descripción:**

Implementar `OllamaCloudProvider` en `backend/app/llm/ollama_cloud_provider.py` con conexión WebSocket a Ollama Cloud (wss://api.ollama.ai). Soportar autenticación con usuario/contraseña. Implementar streaming de respuestas. Agregar manejo de desconexión y reconexión automática. Incluir logging detallado de ciclo de vida de conexión.

**Criterios de Aceptación:**
- [ ] Clase `OllamaCloudProvider` creada en `backend/app/llm/ollama_cloud_provider.py`
- [ ] Implementa todos los métodos de `LLMProvider`
- [ ] Lee `OLLAMA_USERNAME`, `OLLAMA_PASSWORD`, `OLLAMA_MODEL` desde env vars
- [ ] Conexión WebSocket a `wss://api.ollama.ai` funcional
- [ ] Autenticación con usuario/contraseña implementada
- [ ] Método `inference()` retorna string completo
- [ ] Manejo de desconexión y reconexión automática
- [ ] Logging de conexión, autenticación e inferencia
- [ ] Timeout configurable (default 30s)

---

### TASK-005: Agregar validación de credenciales

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | M |
| Complejidad | media |
| Sección de Spec | Requisitos No-Funcionales (Seguridad) |
| Dependencias | TASK-003, TASK-004 |

**Descripción:**

Implementar método `validate_credentials()` en ambos proveedores (Groq y Ollama Cloud). Validar que las credenciales sean válidas en tiempo de inicialización y proporcionar mensajes de error claros. Asegurar que las credenciales no se expongan en logs ni en mensajes de error. Crear utilidad centralizada de validación.

**Criterios de Aceptación:**
- [ ] Método `validate_credentials()` implementado en ambos proveedores
- [ ] Validación de credenciales al inicializar proveedor
- [ ] Excepciones `LLMAuthenticationError` con mensajes claros
- [ ] API keys y contraseñas NO aparecen en logs
- [ ] Logs muestran "***" para credenciales sensitivas
- [ ] Tests validan detección de credenciales inválidas

---

### TASK-006: Refactorizar agents.py para inyección de dependencias

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | L |
| Complejidad | alta |
| Sección de Spec | SPEC-001, Requisitos Funcionales (5) |
| Dependencias | TASK-001, TASK-003, TASK-004, TASK-005 |

**Descripción:**

Refactorizar `backend/app/crew/agents.py` para recibir `LLMProvider` como parámetro en constructores de los 3 agentes (Market Researcher, Financial Analyst, Investment Strategist). Remover imports específicos de proveedores. Agregar documentación clara de cómo se inyecta el proveedor. Mantener compatibilidad con CrewAI framework.

**Criterios de Aceptación:**
- [ ] Los 3 agentes aceptan `llm_provider: LLMProvider` en constructor
- [ ] No hay imports específicos de Groq o Ollama en agents.py
- [ ] Cada agente pasa el proveedor a su LLM CrewAI
- [ ] Docstrings explican inyección de dependencias
- [ ] Tests unitarios de agents pasan sin cambios
- [ ] Ejemplos de uso en docstrings

---

### TASK-007: Refactorizar tasks.py para usar proveedor inyectado

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | M |
| Complejidad | media |
| Sección de Spec | SPEC-001, Requisitos Funcionales (5) |
| Dependencias | TASK-006 |

**Descripción:**

Refactorizar `backend/app/crew/tasks.py` para asegurar que las tareas usen el proveedor LLM inyectado en los agentes. Revisar que no haya lógica de creación de LLM a nivel de tareas. Validar que el flujo de datos entre agentes sigue siendo correcto.

**Criterios de Aceptación:**
- [ ] No hay lógica de creación de LLM en tasks.py
- [ ] Tasks usan el proveedor del agente
- [ ] Comunicación entre agentes (Researcher → Analyst → Strategist) funciona
- [ ] Tests de integración de tareas pasan

---

### TASK-008: Crear factory para instanciar proveedores

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | M |
| Complejidad | media |
| Sección de Spec | SPEC-001, Requisitos Funcionales (4, 7) |
| Dependencias | TASK-003, TASK-004 |

**Descripción:**

Crear archivo `backend/app/llm/factory.py` con factory class que instancie el proveedor correcto basado en variable de entorno `LLM_PROVIDER`. Factory debe leer todas las credenciales necesarias, validarlas, y retornar instancia lista para usar. Soportar valores: "groq", "ollama-cloud". Default a "groq".

**Criterios de Aceptación:**
- [ ] Factory class `LLMProviderFactory` creada en `backend/app/llm/factory.py`
- [ ] Método `create_provider()` lee `LLM_PROVIDER` env var
- [ ] Valida credenciales antes de retornar instancia
- [ ] Soporta "groq" y "ollama-cloud"
- [ ] Default a "groq" si no especificado
- [ ] Lanza excepción clara si proveedor desconocido
- [ ] Logging de qué proveedor se está usando

---

### TASK-009: Actualizar main.py para inicializar y pasar proveedor

| Campo | Valor |
|-------|-------|
| Especialidad | backend |
| Estimación | M |
| Complejidad | media |
| Sección de Spec | SPEC-001, Requisitos Funcionales (4, 5) |
| Dependencias | TASK-006, TASK-007, TASK-008 |

**Descripción:**

Actualizar `backend/app/main.py` para instanciar proveedor LLM al startup usando factory, validar credenciales, y pasar el proveedor a todos los agentes CrewAI. Agregar healthcheck que valide conexión a LLM. Implementar shutdown graceful.

**Criterios de Aceptación:**
- [ ] `main.py` instancia `LLMProviderFactory.create_provider()` en startup
- [ ] Credenciales se validan al iniciar (falla fast si inválidas)
- [ ] Proveedor se inyecta en los 3 agentes
- [ ] Endpoint `/health` valida conexión a LLM
- [ ] Logs muestran qué proveedor se está usando
- [ ] Shutdown graceful del proveedor
- [ ] Tests de integración con ambos proveedores

---

### TASK-010: Tests unitarios para GroqProvider

| Campo | Valor |
|-------|-------|
| Especialidad | testing |
| Estimación | M |
| Complejidad | media |
| Sección de Spec | SPEC-001, AC-8 |
| Dependencias | TASK-003 |

**Descripción:**

Crear suite de tests unitarios para `GroqProvider` en `backend/tests/unit/llm/test_groq_provider.py`. Mockear llamadas a Groq API. Validar inferencia correcta, manejo de errores, reintentos, y logging. Alcanzar mínimo 90% de cobertura.

**Criterios de Aceptación:**
- [ ] Archivo `backend/tests/unit/llm/test_groq_provider.py` creado
- [ ] Test de inferencia exitosa con mock de Groq API
- [ ] Test de autenticación exitosa
- [ ] Test de credenciales inválidas (raises `LLMAuthenticationError`)
- [ ] Test de reintentos en caso de timeout
- [ ] Test de logging de tokens y latencia
- [ ] Cobertura ≥ 90% para `groq_provider.py`

---

### TASK-011: Tests unitarios para OllamaCloudProvider

| Campo | Valor |
|-------|-------|
| Especialidad | testing |
| Estimación | L |
| Complejidad | alta |
| Sección de Spec | SPEC-001, AC-8 |
| Dependencias | TASK-004 |

**Descripción:**

Crear suite de tests unitarios para `OllamaCloudProvider` en `backend/tests/unit/llm/test_ollama_cloud_provider.py`. Mockear conexión WebSocket usando `unittest.mock.AsyncMock`. Validar conexión, autenticación, inferencia, streaming, desconexión y reconexión. Alcanzar mínimo 90% de cobertura.

**Criterios de Aceptación:**
- [ ] Archivo `backend/tests/unit/llm/test_ollama_cloud_provider.py` creado
- [ ] Test de conexión WebSocket exitosa
- [ ] Test de autenticación exitosa
- [ ] Test de inferencia exitosa con streaming
- [ ] Test de credenciales inválidas (raises `LLMAuthenticationError`)
- [ ] Test de reconexión automática en desconexión
- [ ] Test de timeout
- [ ] Test de logging
- [ ] Cobertura ≥ 90% para `ollama_cloud_provider.py`

---

### TASK-012: Tests de integración completos

| Campo | Valor |
|-------|-------|
| Especialidad | testing |
| Estimación | L |
| Complejidad | alta |
| Sección de Spec | SPEC-001, AC-3, AC-4, AC-5 |
| Dependencias | TASK-009, TASK-010, TASK-011 |

**Descripción:**

Crear tests de integración que validen el flujo completo: factory instancia proveedor → main.py lo inyecta en agentes → agentes pueden hacer inferencias. Tests deben cubrir ambos proveedores. Usar fixtures para configurar env vars. Alcanzar mínimo 85% de cobertura del módulo llm.

**Criterios de Aceptación:**
- [ ] Archivo `backend/tests/integration/llm/test_llm_integration.py` creado
- [ ] Test de factory con `LLM_PROVIDER=groq`
- [ ] Test de factory con `LLM_PROVIDER=ollama-cloud`
- [ ] Test de main.py instancia proveedor correctamente
- [ ] Test de agentes reciben proveedor inyectado
- [ ] Test de agente puede hacer inferencia
- [ ] Test de cambio de proveedor en runtime (env var + reinicio)
- [ ] Cobertura ≥ 85% para módulo llm

---

### TASK-013: Tests de cambio de proveedor en runtime

| Campo | Valor |
|-------|-------|
| Especialidad | testing |
| Estimación | M |
| Complejidad | media |
| Sección de Spec | SPEC-001, AC-5 |
| Dependencias | TASK-012 |

**Descripción:**

Crear test específico que valide que cambiar `LLM_PROVIDER` env var y reiniciar la aplicación resulta en cambio de proveedor sin errores. Test debe verificar que nuevas inferencias usan el nuevo proveedor.

**Criterios de Aceptación:**
- [ ] Test inicia app con `LLM_PROVIDER=groq`
- [ ] Hace inferencia exitosa
- [ ] Cambia a `LLM_PROVIDER=ollama-cloud`
- [ ] Reinicia app
- [ ] Hace inferencia exitosa con nuevo proveedor
- [ ] Logs muestran cambio de proveedor

---

### TASK-014: Actualizar README.md

| Campo | Valor |
|-------|-------|
| Especialidad | documentación |
| Estimación | M |
| Complejidad | baja |
| Sección de Spec | SPEC-001, Implementación |
| Dependencias | TASK-009 |

**Descripción:**

Actualizar `README.md` con secciones nuevas: "Configuración de Proveedor LLM", "Usando Groq", "Usando Ollama Cloud". Incluir variables de entorno necesarias, ejemplos de configuración, y instrucciones de instalación de dependencias.

**Criterios de Aceptación:**
- [ ] Sección "Configuración de Proveedor LLM" agregada
- [ ] Variables de entorno documentadas para ambos proveedores
- [ ] Ejemplos de `.env` para Groq y Ollama Cloud
- [ ] Instrucciones de instalación de `ollama` Python package
- [ ] Instrucciones de instalación de `aiohttp` para WebSocket

---

### TASK-015: Documentar variables de entorno

| Campo | Valor |
|-------|-------|
| Especialidad | documentación |
| Estimación | S |
| Complejidad | baja |
| Sección de Spec | SPEC-001, Configuración |
| Dependencias | Ninguna |

**Descripción:**

Crear archivo `backend/.env.example` actualizado con todas las variables de entorno necesarias: `LLM_PROVIDER`, `GROQ_API_KEY`, `GROQ_MODEL`, `OLLAMA_USERNAME`, `OLLAMA_PASSWORD`, `OLLAMA_MODEL`. Incluir comentarios explicativos y valores por defecto.

**Criterios de Aceptación:**
- [ ] Archivo `backend/.env.example` existe
- [ ] `LLM_PROVIDER` documentada con opciones: groq | ollama-cloud
- [ ] Todas las variables Groq documentadas
- [ ] Todas las variables Ollama documentadas
- [ ] Comentarios explican cada variable
- [ ] Valores por defecto son claros

---

### TASK-016: Crear migration guide de Groq → Ollama Cloud

| Campo | Valor |
|-------|-------|
| Especialidad | documentación |
| Estimación | M |
| Complejidad | baja |
| Sección de Spec | SPEC-001, Implementación |
| Dependencias | TASK-014, TASK-015 |

**Descripción:**

Crear archivo `docs/MIGRATION_GUIDE.md` que explique paso a paso cómo cambiar de Groq a Ollama Cloud. Incluir prerequisitos, instalación, configuración, testing, y troubleshooting. Incluir ejemplos de comandos y verificación.

**Criterios de Aceptación:**
- [ ] Archivo `docs/MIGRATION_GUIDE.md` creado
- [ ] Sección de Prerequisites (cuenta Ollama, acceso)
- [ ] Sección de Instalación (dependencias Python)
- [ ] Sección de Configuración (.env, variables)
- [ ] Sección de Testing (endpoints para validar)
- [ ] Sección de Troubleshooting (errores comunes)
- [ ] Ejemplos de curl para testing
- [ ] Rollback instructions si es necesario

---

## Dependency Graph

```
TASK-001 (LLMProvider interface)
├── TASK-002 (Exceptions)
│   ├── TASK-003 (GroqProvider)
│   │   ├── TASK-005 (Validación credenciales)
│   │   │   ├── TASK-008 (Factory)
│   │   │   │   └── TASK-009 (main.py)
│   │   │   │       ├── TASK-012 (Integration tests)
│   │   │   │       │   └── TASK-013 (Runtime switching tests)
│   │   │   │       │
│   │   │   │       └── TASK-006 (agents.py refactor)
│   │   │   │           └── TASK-007 (tasks.py refactor)
│   │   │   │
│   │   │   └── TASK-010 (GroqProvider unit tests)
│   │   │
│   │   └── TASK-004 (OllamaCloudProvider)
│   │       ├── TASK-005 (Validación credenciales)
│   │       └── TASK-011 (OllamaCloudProvider unit tests)
│
└── TASK-014 (README update)
└── TASK-015 (.env.example)
    └── TASK-016 (Migration guide)
```

---

## Implementation Order

**Phase 1 - Foundation (días 1-2)**
Tareas con cero dependencias que sientan las bases.
- TASK-001: Crear clase abstracta LLMProvider
- TASK-002: Crear excepciones personalizadas

Estas dos pueden ejecutarse en paralelo.

**Phase 2 - Provider Implementation (días 3-6)**
Implementación de ambos proveedores en paralelo.
- TASK-003: Refactorizar GroqProvider (backend)
- TASK-004: Implementar OllamaCloudProvider (backend)

Pueden ejecutarse en paralelo. Ambas dependen de TASK-001 y TASK-002.

**Phase 3 - Validation & Credentials (días 7-9)**
Validación transversal y factory.
- TASK-005: Agregar validación de credenciales (backend)
- TASK-008: Crear factory para instanciar proveedores (backend)

Pueden ejecutarse en paralelo después de Phase 2.

**Phase 4 - Integration (días 10-12)**
Inyección de dependencias en la aplicación.
- TASK-006: Refactorizar agents.py (backend)
- TASK-007: Refactorizar tasks.py (backend)
- TASK-009: Actualizar main.py (backend)

TASK-006 y TASK-007 pueden hacerse en paralelo. TASK-009 depende de ambas.

**Phase 5 - Testing (días 13-17)**
Suite completa de tests.
- TASK-010: Tests unitarios GroqProvider (testing)
- TASK-011: Tests unitarios OllamaCloudProvider (testing)

Pueden hacerse en paralelo.

- TASK-012: Tests de integración (testing)
- TASK-013: Tests de cambio de proveedor (testing)

Dependen de TASK-010 y TASK-011.

**Phase 6 - Documentation (días 18-20)**
Documentación y guías.
- TASK-014: Actualizar README.md (docs)
- TASK-015: Documentar variables de entorno (docs)

Pueden hacerse en paralelo.

- TASK-016: Crear migration guide (docs)

Depende de TASK-014 y TASK-015.

---

## Risk Items

| Tarea | Riesgo | Probabilidad | Impacto | Mitigación |
|-------|--------|-------------|--------|-----------|
| TASK-004 | WebSocket connection en prod puede ser inestable; conexiones dropping | Media | Alto | Implementar reconnect automático con backoff exponencial; tests con latencia simulada |
| TASK-004 | Ollama Cloud API puede cambiar su contrato | Baja | Alto | Confirmar versión de `ollama-python-client` que soportamos; pin versión en requirements.txt |
| TASK-009 | Cambio en main.py podría romper startup si hay errores en credenciales | Media | Alto | Validar credenciales ANTES de crear agentes; fallback a healthcheck reducido |
| TASK-011 | Mock de WebSocket puede no capturar edge cases reales | Media | Medio | Agregar fixture reutilizable; revisar tests con team antes de marcar done |
| TASK-012 | Integración con ambos proveedores requiere fixture complejo | Media | Medio | Crear base fixture reutilizable; parametrizar tests para ambos providers |
| TASK-013 | Cambio en runtime (env var) puede tener race conditions | Baja | Medio | Tests unitarios con AsyncMock; documentar que reinicio es requerido |
| TASK-016 | Documentación puede quedarse out of date rápidamente | Media | Bajo | Incluir checksum o version en migration guide; revisar cada quarter |

---

## Estimación Total

- **Total de Tareas:** 16
- **Estimación Total:** 30 días (6 semanas a 5 días/semana)
- **Breakdown por Especialidad:**
  - Backend: 9 tareas (~18 días)
  - Testing: 4 tareas (~7 días)
  - Documentación: 3 tareas (~5 días)

- **Breakdown por Fase:**
  - Phase 1: 2 tareas (1 día)
  - Phase 2: 2 tareas (4 días)
  - Phase 3: 2 tareas (3 días)
  - Phase 4: 3 tareas (4 días)
  - Phase 5: 4 tareas (10 días)
  - Phase 6: 3 tareas (5 días)
  - Buffer: 2 días

---

## Notes

- Las tareas pueden ejecutarse en paralelo dentro de cada fase, reduciendo tiempo total.
- Se recomienda ejecutar Phase 1-2 antes de iniciar Phase 3 para mantener arquitectura coherente.
- Todos los tests deben pasar con cobertura ≥ 85% antes de considerar SPEC-001 implementada.
- Considerar pair programming para TASK-004 y TASK-011 debido a complejidad de WebSocket.
