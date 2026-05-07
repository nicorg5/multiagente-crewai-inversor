"""
Groq LLM Provider implementation.

This provider implements the LLMProvider interface for Groq API.
It handles API key validation, inference, and logging.
"""

import os
import logging
from typing import Dict, Any, Optional
from crewai import LLM

from .provider import LLMProvider
from .exceptions import LLMAuthenticationError, LLMInferenceError, LLMProviderError

logger = logging.getLogger(__name__)


class GroqProvider(LLMProvider):
    """
    Groq LLM Provider.

    This provider uses the Groq API for inference. It requires a GROQ_API_KEY
    environment variable to be set.

    Supported models:
    - groq/llama-3.1-8b-instant (default, stable with tools)
    - groq/llama-3.3-70b-versatile (more powerful)
    - groq/openai/gpt-oss-20b (alternative)

    Example:
        ```python
        provider = GroqProvider(model="groq/llama-3.1-8b-instant")
        provider.validate_credentials()
        response = provider.inference("What is 2+2?")
        print(response)
        ```
    """

    DEFAULT_MODEL = "groq/llama-3.1-8b-instant"

    def __init__(self, model: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize GroqProvider.

        Args:
            model (str, optional): Model to use. If not provided, uses GROQ_MODEL env var
                                  or defaults to DEFAULT_MODEL.
            api_key (str, optional): API key for Groq. If not provided, uses GROQ_API_KEY env var.
        """
        self.model = model or os.getenv("GROQ_MODEL", self.DEFAULT_MODEL)
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self._llm: Optional[LLM] = None
        self._validate_and_create_llm()

    def _validate_and_create_llm(self):
        """Validate credentials and create LLM instance."""
        if not self.api_key:
            raise LLMAuthenticationError(
                "GROQ_API_KEY not found in environment variables",
                provider="groq",
                model=self.model,
            )

        try:
            self._llm = LLM(
                model=self.model,
                api_key=self.api_key,
                tool_choice="auto",  # Required for tool use with Groq
            )
            logger.info(f"GroqProvider initialized with model: {self.model}")
        except Exception as e:
            raise LLMProviderError(
                f"Failed to initialize Groq LLM: {str(e)}",
                provider="groq",
                model=self.model,
                original_error=e,
            )

    def inference(self, prompt: str, **kwargs) -> str:
        """
        Execute an inference request to Groq.

        Args:
            prompt (str): The input prompt.
            **kwargs: Additional parameters (temperature, max_tokens, etc.)

        Returns:
            str: The model's response.

        Raises:
            LLMInferenceError: If the inference fails.
        """
        if not self._llm:
            raise LLMProviderError(
                "LLM not initialized",
                provider="groq",
                model=self.model,
            )

        try:
            logger.debug(f"Groq inference - Prompt length: {len(prompt)} chars")

            # Use CrewAI's LLM.call() method for inference
            response = self._llm.call(prompt=prompt, **kwargs)

            logger.info(
                f"Groq inference successful - "
                f"Model: {self.model}, "
                f"Prompt tokens: {len(prompt.split())}, "
                f"Response length: {len(str(response).split())} tokens"
            )

            return str(response)

        except Exception as e:
            logger.error(f"Groq inference failed: {str(e)}")
            raise LLMInferenceError(
                f"Inference failed: {str(e)}",
                provider="groq",
                model=self.model,
                original_error=e,
            )

    def supports_tool_use(self) -> bool:
        """
        Check if Groq model supports tool use.

        Returns:
            bool: True, as Groq supports tool calling with tool_choice="auto".
        """
        return True

    def get_config(self) -> Dict[str, Any]:
        """
        Get provider configuration.

        Returns:
            Dict with provider settings.
        """
        return {
            "provider": "groq",
            "model": self.model,
            "supports_tool_use": self.supports_tool_use(),
            "api_url": "https://api.groq.com/openai/v1",
        }

    def validate_credentials(self) -> bool:
        """
        Validate Groq credentials.

        Returns:
            bool: True if credentials are valid.

        Raises:
            LLMAuthenticationError: If credentials are invalid.
        """
        if not self.api_key:
            raise LLMAuthenticationError(
                "GROQ_API_KEY is not set",
                provider="groq",
                model=self.model,
            )

        if not self._llm:
            raise LLMAuthenticationError(
                "Failed to initialize Groq LLM",
                provider="groq",
                model=self.model,
            )

        logger.info("Groq credentials validated successfully")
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
                provider="groq",
                model=self.model,
            )
        return self._llm
