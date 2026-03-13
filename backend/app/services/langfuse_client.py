import os
import logging
from langfuse import Langfuse

logger = logging.getLogger(__name__)

# Cliente global de LangFuse
langfuse_client = None


def init_langfuse():
    """Inicializa el cliente de LangFuse para observabilidad básica."""
    global langfuse_client

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    host = os.getenv("LANGFUSE_HOST", "http://localhost:3000")

    if public_key and secret_key:
        try:
            langfuse_client = Langfuse(
                public_key=public_key,
                secret_key=secret_key,
                host=host
            )
            logger.info(f"LangFuse inicializado correctamente. Host: {host}")
            print(f"LangFuse inicializado correctamente. Host: {host}")
        except Exception as e:
            logger.error(f"Error inicializando LangFuse: {e}")
            print(f"Error inicializando LangFuse: {e}")
    else:
        logger.warning("LangFuse no configurado (faltan API keys)")
        print("LangFuse no configurado (faltan API keys)")


def get_langfuse_client():
    """Retorna el cliente de LangFuse."""
    return langfuse_client