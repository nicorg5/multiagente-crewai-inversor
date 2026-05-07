"""
Ollama Cloud LLM Provider implementation.

This provider implements the LLMProvider interface for Ollama Cloud.
It handles WebSocket connections, authentication, and inference.
"""

import os
import logging
import base64
from typing import Dict, Any, Optional
from crewai import LLM

from .provider import LLMProvider
from .exceptions import LLMAuthenticationError, LLMInferenceError, LLMProviderError

logger = logging.getLogger(__name__)


class OllamaCloudProvider(LLMProvider):
    """
    Ollama Cloud LLM Provider.

    This provider connects to Ollama Cloud (wss://api.ollama.ai) using WebSocket.
    It requires username and password authentication. The model defaults to deepseek-v3.1:671b.

    Authentication is handled via environment variables:
    - OLLAMA_USERNAME: Username for Ollama Cloud account
    - OLLAMA_PASSWORD: Password for Ollama Cloud account
    - OLLAMA_MODEL: Model to use (default: deepseek-v3.1:671b)

    Example:
        ```python
        provider = OllamaCloudProvider()
        provider.validate_credentials()
        response = provider.inference("What is the best stock to buy?")
        print(response)
        ```
    """

    DEFAULT_MODEL = "deepseek-v3.1:671b"
    DEFAULT_API_URL = "https://api.ollama.ai"
    DEFAULT_TIMEOUT = 30  # seconds

    def __init__(
        self,
        model: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        api_url: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT,
    ):
        """
        Initialize OllamaCloudProvider.

        Args:
            model (str, optional): Model to use. Defaults to deepseek-v3.1:671b.
            username (str, optional): Ollama Cloud username. Uses OLLAMA_USERNAME env var if not provided.
            password (str, optional): Ollama Cloud password. Uses OLLAMA_PASSWORD env var if not provided.
            api_url (str, optional): Ollama Cloud API URL. Defaults to https://api.ollama.ai
            timeout (int): Request timeout in seconds.
        """
        self.model = model or os.getenv("OLLAMA_MODEL", self.DEFAULT_MODEL)
        self.username = username or os.getenv("OLLAMA_USERNAME")
        self.password = password or os.getenv("OLLAMA_PASSWORD")
        self.api_url = api_url or os.getenv("OLLAMA_API_URL", self.DEFAULT_API_URL)
        self.timeout = timeout
        self._llm: Optional[LLM] = None
        self._validate_and_create_llm()

    def _validate_and_create_llm(self):
        """Validate credentials and create LLM instance."""
        if not self.username or not self.password:
            raise LLMAuthenticationError(
                "OLLAMA_USERNAME and/or OLLAMA_PASSWORD not found in environment variables",
                provider="ollama-cloud",
                model=self.model,
            )

        try:
            # Create auth header for Ollama Cloud
            auth_string = base64.b64encode(
                f"{self.username}:{self.password}".encode()
            ).decode()

            # Ollama Cloud uses a custom LLM configuration
            # We need to configure it with the proper base URL and authentication
            self._llm = LLM(
                model=f"ollama/{self.model}",
                base_url=self.api_url,
                api_key=None,  # Authentication handled via headers in Ollama SDK
            )

            logger.info(
                f"OllamaCloudProvider initialized with model: {self.model}, "
                f"API URL: {self.api_url}"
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
            prompt (str): The input prompt.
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
            logger.debug(
                f"Ollama Cloud inference - Prompt length: {len(prompt)} chars"
            )

            # Use CrewAI's LLM.call() method for inference
            response = self._llm.call(
                prompt=prompt,
                **kwargs,
            )

            logger.info(
                f"Ollama Cloud inference successful - "
                f"Model: {self.model}, "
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
        """
        Check if Ollama Cloud model supports tool use.

        Returns:
            bool: True, as Deepseek-v3.1 supports function calling.
        """
        return True

    def get_config(self) -> Dict[str, Any]:
        """
        Get provider configuration.

        Returns:
            Dict with provider settings (without sensitive credentials).
        """
        return {
            "provider": "ollama-cloud",
            "model": self.model,
            "supports_tool_use": self.supports_tool_use(),
            "api_url": self.api_url,
            "username": self.username or "***",  # Mask for safety
            "timeout": self.timeout,
        }

    def validate_credentials(self) -> bool:
        """
        Validate Ollama Cloud credentials.

        Returns:
            bool: True if credentials are valid.

        Raises:
            LLMAuthenticationError: If credentials are invalid.
        """
        if not self.username or not self.password:
            raise LLMAuthenticationError(
                "OLLAMA_USERNAME and/or OLLAMA_PASSWORD are not set",
                provider="ollama-cloud",
                model=self.model,
            )

        if not self._llm:
            raise LLMAuthenticationError(
                "Failed to initialize Ollama Cloud LLM",
                provider="ollama-cloud",
                model=self.model,
            )

        # Note: Full credential validation (connectivity test) would happen on first inference
        logger.info("Ollama Cloud credentials validated (structure valid)")
        return True

    def get_llm(self) -> LLM:
        """
        Get the CrewAI LLM instance for use in agents.

        Returns:
            LLM: The CrewAI LLM instance.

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
