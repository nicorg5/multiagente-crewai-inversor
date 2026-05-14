"""
Ollama Cloud LLM Provider implementation.

This provider implements the LLMProvider interface for Ollama Cloud.
Authentication uses an API key generated at https://ollama.com/settings/keys.
"""

import os
import logging
from typing import Dict, Any, Optional
from crewai import LLM

from .provider import LLMProvider
from .exceptions import LLMAuthenticationError, LLMInferenceError, LLMProviderError

logger = logging.getLogger(__name__)


class OllamaCloudProvider(LLMProvider):
    """
    Ollama Cloud LLM Provider.

    Connects to Ollama Cloud (https://ollama.com/api) using an API key.
    Generate your key at: https://ollama.com/settings/keys

    Environment variables:
    - OLLAMA_API_KEY: API key for Ollama Cloud (required)
    - OLLAMA_MODEL: Model to use (default: llama3.2:3b)

    Example:
        ```python
        provider = OllamaCloudProvider()
        provider.validate_credentials()
        response = provider.inference("What is the best stock to buy?")
        print(response)
        ```
    """

    DEFAULT_MODEL = "ministral-3:3b-cloud"
    BASE_URL = "https://ollama.com/v1"

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        """
        Initialize OllamaCloudProvider.

        Args:
            model: Model to use. Defaults to OLLAMA_MODEL env var or llama3.2:3b.
            api_key: Ollama Cloud API key. Defaults to OLLAMA_API_KEY env var.
        """
        self.model = model or os.getenv("OLLAMA_MODEL", self.DEFAULT_MODEL)
        self.api_key = api_key or os.getenv("OLLAMA_API_KEY")
        self._llm: Optional[LLM] = None
        self._validate_and_create_llm()

    def _validate_and_create_llm(self):
        """Validate credentials and create LLM instance."""
        if not self.api_key:
            raise LLMAuthenticationError(
                "OLLAMA_API_KEY not found in environment variables. "
                "Generate one at https://ollama.com/settings/keys",
                provider="ollama-cloud",
                model=self.model,
            )

        try:
            # Use openai/ prefix so LiteLLM sends Authorization: Bearer correctly
            self._llm = LLM(
                model=f"openai/{self.model}",
                base_url=self.BASE_URL,
                api_key=self.api_key,
            )
            logger.info(
                f"OllamaCloudProvider initialized with model: {self.model}, "
                f"base_url: {self.BASE_URL}"
            )
        except Exception as e:
            raise LLMProviderError(
                f"Failed to initialize Ollama Cloud LLM: {str(e)}",
                provider="ollama-cloud",
                model=self.model,
                original_error=e,
            )

    def inference(self, prompt: str, **kwargs) -> str:
        """
        Execute an inference request to Ollama Cloud.

        Args:
            prompt: The input prompt.
            **kwargs: Additional parameters (temperature, top_p, etc.)

        Returns:
            str: The model's response.

        Raises:
            LLMInferenceError: If the inference fails.
        """
        if not self._llm:
            raise LLMProviderError(
                "LLM not initialized",
                provider="ollama-cloud",
                model=self.model,
            )

        try:
            response = self._llm.call(prompt=prompt, **kwargs)
            logger.info(
                f"Ollama Cloud inference successful - Model: {self.model}, "
                f"Prompt tokens: {len(prompt.split())}, "
                f"Response length: {len(str(response).split())} tokens"
            )
            return str(response)
        except Exception as e:
            logger.error(f"Ollama Cloud inference failed: {str(e)}")
            raise LLMInferenceError(
                f"Inference failed: {str(e)}",
                provider="ollama-cloud",
                model=self.model,
                original_error=e,
            )

    def supports_tool_use(self) -> bool:
        return True

    def get_config(self) -> Dict[str, Any]:
        return {
            "provider": "ollama-cloud",
            "model": self.model,
            "supports_tool_use": self.supports_tool_use(),
            "base_url": self.BASE_URL,
        }

    def validate_credentials(self) -> bool:
        """
        Validate Ollama Cloud credentials.

        Raises:
            LLMAuthenticationError: If API key is missing or LLM failed to initialize.
        """
        if not self.api_key:
            raise LLMAuthenticationError(
                "OLLAMA_API_KEY is not set",
                provider="ollama-cloud",
                model=self.model,
            )

        if not self._llm:
            raise LLMAuthenticationError(
                "Failed to initialize Ollama Cloud LLM",
                provider="ollama-cloud",
                model=self.model,
            )

        logger.info("Ollama Cloud credentials validated successfully")
        return True

    def get_llm(self) -> LLM:
        """
        Get the CrewAI LLM instance for use in agents.

        Raises:
            LLMProviderError: If LLM is not initialized.
        """
        if not self._llm:
            raise LLMProviderError(
                "LLM not initialized",
                provider="ollama-cloud",
                model=self.model,
            )
        return self._llm
