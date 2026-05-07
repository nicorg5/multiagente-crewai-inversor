"""
Abstract base class for LLM providers.

This module defines the LLMProvider interface that all concrete LLM providers
must implement. This abstraction allows switching between different LLM providers
(Groq, Ollama Cloud, etc.) without changing the logic of agents and tasks.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class LLMProvider(ABC):
    """
    Abstract base class for LLM providers.

    All concrete LLM provider implementations must inherit from this class
    and implement all abstract methods. This ensures a consistent interface
    for the CrewAI agents and tasks.

    Example:
        Create a custom provider by subclassing LLMProvider:

        ```python
        class CustomProvider(LLMProvider):
            def inference(self, prompt: str, **kwargs) -> str:
                # Implementation specific to custom LLM
                return response

            def supports_tool_use(self) -> bool:
                return True

            def get_config(self) -> dict:
                return {"model": "custom-model", ...}

            def validate_credentials(self) -> bool:
                # Validate provider credentials
                return True
        ```
    """

    @abstractmethod
    def inference(self, prompt: str, **kwargs) -> str:
        """
        Execute an inference request to the LLM.

        Args:
            prompt (str): The input prompt for the LLM.
            **kwargs: Additional provider-specific parameters (temperature, top_p, etc.)

        Returns:
            str: The LLM's response as a string.

        Raises:
            LLMInferenceError: If the inference request fails.
            LLMProviderError: If a provider-specific error occurs.

        Example:
            ```python
            response = provider.inference(
                prompt="What is the best stock to buy?",
                temperature=0.7,
                max_tokens=500
            )
            ```
        """
        pass

    @abstractmethod
    def supports_tool_use(self) -> bool:
        """
        Check if the provider supports tool/function calling.

        Returns:
            bool: True if the provider supports tool use, False otherwise.

        Note:
            Tool use (function calling) allows the LLM to request execution
            of specific functions or tools. Not all models support this feature.

        Example:
            ```python
            if provider.supports_tool_use():
                # Configure tools for the agent
                agent.tools = [tool1, tool2]
            ```
        """
        pass

    @abstractmethod
    def get_config(self) -> Dict[str, Any]:
        """
        Get the current configuration of the provider.

        Returns:
            Dict[str, Any]: Configuration dictionary containing provider-specific
                           settings (model name, API endpoints, etc.)

        Example:
            ```python
            config = provider.get_config()
            print(f"Using model: {config['model']}")
            print(f"API URL: {config.get('api_url', 'N/A')}")
            ```
        """
        pass

    @abstractmethod
    def validate_credentials(self) -> bool:
        """
        Validate that the provider has valid credentials and can be used.

        This method should be called during initialization to fail fast if
        credentials are missing or invalid.

        Returns:
            bool: True if credentials are valid, False otherwise.

        Raises:
            LLMAuthenticationError: If credentials are invalid or missing.

        Example:
            ```python
            try:
                provider.validate_credentials()
                print("Provider is ready to use")
            except LLMAuthenticationError as e:
                print(f"Authentication failed: {e}")
            ```
        """
        pass
