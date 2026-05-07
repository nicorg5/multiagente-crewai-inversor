"""
Main FastAPI application with LLM provider initialization.

This module initializes the FastAPI app, configures middleware, and sets up
the LLM provider that will be used by all agents. The provider is instantiated
on startup and injected into routes.
"""

import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .api.routes import router as api_router
from .services.langfuse_client import init_langfuse
from .llm.factory import LLMProviderFactory
from .llm.provider import LLMProvider
from .llm.exceptions import LLMProviderError, LLMAuthenticationError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()

# Inicializar Observabilidad
init_langfuse()

# Create FastAPI app
app = FastAPI(title="Sistema Multiagente de Inversiones")

# Global reference to LLM provider (initialized on startup)
_llm_provider: LLMProvider = None


def get_llm_provider() -> LLMProvider:
    """
    Get the global LLM provider instance.

    Returns:
        LLMProvider: The initialized provider.

    Raises:
        RuntimeError: If provider has not been initialized yet.
    """
    global _llm_provider
    if _llm_provider is None:
        raise RuntimeError("LLM provider has not been initialized")
    return _llm_provider


# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    Initialize LLM provider on application startup.

    This is called once when the FastAPI app starts. It creates the LLM provider
    based on environment variables and validates credentials.

    Raises:
        Exit: If provider initialization or credential validation fails.
    """
    global _llm_provider

    try:
        logger.info("Initializing LLM provider...")
        _llm_provider = LLMProviderFactory.create_provider()
        logger.info("LLM provider initialized successfully")
    except LLMAuthenticationError as e:
        logger.error(f"LLM authentication error during startup: {e}")
        raise RuntimeError(f"Failed to authenticate LLM provider: {e}")
    except LLMProviderError as e:
        logger.error(f"LLM provider error during startup: {e}")
        raise RuntimeError(f"Failed to initialize LLM provider: {e}")
    except Exception as e:
        logger.error(f"Unexpected error during LLM provider initialization: {e}")
        raise RuntimeError(f"Unexpected error initializing LLM provider: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Clean up LLM provider on application shutdown.

    This is called when the FastAPI app shuts down. Performs any necessary
    cleanup of the provider (e.g., closing connections).
    """
    global _llm_provider
    if _llm_provider:
        logger.info("Shutting down LLM provider")
        _llm_provider = None


@app.get("/")
async def root():
    """Root endpoint with welcome message."""
    return {"message": "Bienvenido al Sistema Multiagente de Inversiones API"}


@app.get("/health")
async def health():
    """
    Health check endpoint.

    Validates that the LLM provider is initialized and ready to use.

    Returns:
        dict: Health status including LLM provider information.
    """
    try:
        provider = get_llm_provider()
        config = provider.get_config()
        return {
            "status": "healthy",
            "llm_provider": config.get("provider", "unknown"),
            "model": config.get("model", "unknown"),
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
        }


# Incluir rutas (estas usan el provider global)
app.include_router(api_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
