# ADR-001: Cambiar proveedor LLM a Ollama Cloud con Deepseek-v3.1

**Status:** Approved

**Date:** 2026-05-07

**Decision Maker(s):** Nicolás

---

## Context

El agente inversor actualmente usa Groq API para las inferencias del LLM. Estamos evaluando una migración a Ollama Cloud (wss://api.ollama.ai) usando el modelo deepseek-v3.1:671b porque no requiere API Key explícita, permitiendo autenticación únicamente con la cuenta de usuario de Ollama.

### Situación actual

- **Proveedor:** Groq API
- **Modelo:** Sin especificar (inferencia rápida pero capacidad de razonamiento limitada)
- **Autenticación:** API Key en variables de entorno
- **Limitaciones:** Capacidad de razonamiento insuficiente para análisis inversor complejo

### Razones de la migración propuesta

1. **Modelo más potente:** 671B de parámetros vs. modelos más pequeños
2. **Mejor razonamiento:** Deepseek-v3.1 ofrece capacidad de razonamiento superior
3. **Autenticación simplificada:** Solo requiere credenciales de cuenta Ollama, sin API keys explícitas en el código
4. **Control en la nube:** Infraestructura mantenida por Ollama, pero sin exponer secretos en el código

---

## Decision

Implementar una **capa de abstracción LLMProvider** que permita cambiar entre múltiples proveedores de LLM (Groq, Ollama, etc.) sin afectar la lógica del agente inversor.

### Detalles de implementación

1. **Crear interfaz `LLMProvider`** con métodos estándar para inferencia
2. **Implementar `OllamaCloudProvider`** para Ollama Cloud con autenticación por cuenta
3. **Mantener `GroqProvider`** como alternativa
4. **Configurar credenciales** mediante variables de entorno:
   - `OLLAMA_USERNAME`: Usuario de Ollama
   - `OLLAMA_PASSWORD`: Contraseña de Ollama
   - `OLLAMA_MODEL`: `deepseek-v3.1:671b`

5. **Integrar con agentes existentes** usando inyección de dependencias

---

## Consequences

### Ventajas

- Capacidad de razonamiento mejorada para análisis inversor
- Mayor flexibilidad: fácil cambiar entre proveedores
- Facilita testing y comparación de modelos
- Autenticación más segura (sin API keys en el código)

### Desventajas

- **Nueva dependencia:** `ollama-python-client`
- **Mayor latencia:** El modelo de 671B es más lento pero más preciso que alternativas rápidas
- **Configuración requerida:** Necesita credenciales de Ollama configuradas en variables de entorno
- **Costo computacional:** Posible aumento en tiempo de ejecución de análisis

### Trade-offs

El beneficio de mejor razonamiento supera la desventaja de mayor latencia, especialmente para un agente inversor donde la precisión es crítica.

---

## Alternatives Considered

### 1. Mantener Groq API
- **Pro:** Rápido, sin cambios
- **Contra:** Capacidad de razonamiento limitada

### 2. Usar OpenAI API (GPT-4)
- **Pro:** Mejor razonamiento que Groq
- **Contra:** Requiere API key, mayor costo

### 3. Auto-alojar modelo con Ollama local
- **Pro:** Control total, sin dependencias externas
- **Contra:** Requiere recursos computacionales significativos en producción

### 4. **Ollama Cloud + Deepseek-v3.1 (Seleccionada)**
- **Pro:** Balance entre capacidad, autenticación simplificada y costo
- **Contra:** Latencia aumentada

---

## Implementation Notes

- [ ] Crear clase `LLMProvider` abstracta
- [ ] Implementar `OllamaCloudProvider`
- [ ] Refactorizar agents para usar inyección de dependencias
- [ ] Actualizar configuración de variables de entorno
- [ ] Tests de integración con Ollama Cloud
- [ ] Benchmarking: latencia vs. precisión comparado con Groq
- [ ] Documentación de credenciales y setup

---

## References

- [Ollama Cloud API](https://ollama.ai/docs/api)
- [Deepseek-v3.1 Model Card](https://ollama.ai/library/deepseek-v3-1)
- Código actual de agents: `backend/app/crew/agents.py`