"""
Factory for creating LLM provider instances.

This module provides a factory pattern for creating and configuring LLM providers
based on environment variables. It handles validation and instantiation of all
supported providers.
"""

import os
import logging
from typing import Optional, Type

from .provider import LLMProvider
from .groq_provider import GroqProvider
from .ollama_cloud_provider import OllamaCloudProvider
from .exceptions import LLMProviderError, LLMAuthenticationError

logger = logging.getLogger(__name__)

# Mapping of provider names to their classes
PROVIDER_CLASSES: dict[str, Type[LLMProvider]] = {
    "groq": GroqProvider,
    "ollama-cloud": OllamaCloudProvider,
}

# Default provider
DEFAULT_PROVIDER = "groq"


class LLMProviderFactory:
    """
    Factory for creating LLM provider instances.

    This factory reads configuration from environment variables and instantiates
    the appropriate LLM provider. It validates credentials before returning the
    provider instance.

    Supported providers:
    - "groq": Groq API (default)
    - "ollama-cloud": Ollama Cloud (wss://api.ollama.ai)

    Environment variables:
    - LLM_PROVIDER: Which provider to use (default: "groq")
    - GROQ_API_KEY: API key for Groq
    - GROQ_MODEL: Model for Groq (default: groq/llama-3.1-8b-instant)
    - OLLAMA_USERNAME: Username for Ollama Cloud
    - OLLAMA_PASSWORD: Password for Ollama Cloud
    - OLLAMA_MODEL: Model for Ollama (default: deepseek-v3.1:671b)

    Example:
        ```python
        # Create provider (reads from environment)
        provider = LLMProviderFactory.create_provider()

        # Validate it's ready to use
        provider.validate_credentials()

        # Use in agents
        agent = Agent(llm=provider.get_llm(), ...)
        ```
    """

    @staticmethod
    def create_provider(provider_name: Optional[str] = None) -> LLMProvider:
        """
        Create and instantiate an LLM provider.

        Args:
            provider_name (str, optional): Name of the provider to create.
                                         If not provided, uses LLM_PROVIDER env var
                                         or defaults to "groq".

        Returns:
            LLMProvider: Instantiated provider with validated credentials.

        Raises:
            LLMProviderError: If provider name is unknown.
            LLMAuthenticationError: If credentials are invalid or missing.

        Example:
            ```python
            # Using default (from env vars)
            provider = LLMProviderFactory.create_provider()

            # Explicit provider
            provider = LLMProviderFactory.create_provider("ollama-cloud")
            ```
        """
        # Determine provider name
        provider_name = (
            provider_name or os.getenv("LLM_PROVIDER", DEFAULT_PROVIDER)
        ).lower()

        logger.info(f"Creating LLM provider: {provider_name}")

        # Validate provider name
        if provider_name not in PROVIDER_CLASSES:
            available = ", ".join(PROVIDER_CLASSES.keys())
            raise LLMProviderError(
                f"Unknown LLM provider: '{provider_name}'. "
                f"Available providers: {available}",
                provider=provider_name,
            )

        # Get provider class
        provider_class = PROVIDER_CLASSES[provider_name]

        try:
            # Create provider instance (will validate credentials in __init__)
            provider = provider_class()

            # Validate credentials
            provider.validate_credentials()

            # Log successful creation
            config = provider.get_config()
            logger.info(
                f"LLM provider created successfully: "
                f"{provider_name} / {config.get('model', 'unknown model')}"
            )

            return provider

        except LLMAuthenticationError as e:
            logger.error(f"Authentication error creating provider: {e}")
            raise

        except LLMProviderError as e:
            logger.error(f"Error creating provider: {e}")
            raise

        except Exception as e:
            logger.error(f"Unexpected error creating provider: {str(e)}")
            raise LLMProviderError(
                f"Failed to create {provider_name} provider: {str(e)}",
                provider=provider_name,
                original_error=e,
            )

    @staticmethod
    def list_available_providers() -> list[str]:
        """
        Get list of available provider names.

        Returns:
            list[str]: List of provider names.
        """
        return list(PROVIDER_CLASSES.keys())

    @staticmethod
    def get_provider_info(provider_name: str) -> dict:
        """
        Get information about a provider.

        Args:
            provider_name (str): Name of the provider.

        Returns:
            dict: Information about the provider.

        Raises:
            LLMProviderError: If provider not found.

        Example:
            ```python
            info = LLMProviderFactory.get_provider_info("groq")
            print(f"Provider: {info['name']}")
            print(f"Required env vars: {info['required_env_vars']}")
            ```
        """
        provider_info = {
            "groq": {
                "name": "Groq API",
                "description": "Fast LLM inference via Groq API",
                "required_env_vars": ["GROQ_API_KEY"],
                "optional_env_vars": ["GROQ_MODEL"],
                "default_model": "groq/llama-3.1-8b-instant",
                "supported_models": [
                    "groq/llama-3.1-8b-instant",
                    "groq/llama-3.3-70b-versatile",
                    "groq/openai/gpt-oss-20b",
                ],
            },
            "ollama-cloud": {
                "name": "Ollama Cloud",
                "description": "Ollama Cloud inference via API key (https://ollama.com/settings/keys)",
                "required_env_vars": ["OLLAMA_API_KEY"],
                "optional_env_vars": ["OLLAMA_MODEL"],
                "default_model": "ministral-3:3b-cloud",
                "supported_models": [
                    "ministral-3:3b-cloud",
                    "ministral-3:8b-cloud",
                    "nemotron-3-nano:30b-cloud",
                    "deepseek-v4-flash",
                ],
            },
        }

        if provider_name not in provider_info:
            raise LLMProviderError(
                f"Unknown provider: {provider_name}",
                provider=provider_name,
            )

        return provider_info[provider_name]
