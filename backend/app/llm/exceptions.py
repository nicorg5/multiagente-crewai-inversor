"""
Custom exceptions for LLM provider module.

These exceptions provide clear error handling and debugging context
when issues occur with LLM providers.
"""


class LLMProviderError(Exception):
    """
    Base exception for all LLM provider-related errors.

    This is the parent exception for all LLM provider issues. Catching
    this exception will catch any error from the LLM module.

    Example:
        ```python
        try:
            response = provider.inference(prompt)
        except LLMProviderError as e:
            logger.error(f"LLM provider error: {e}")
            # Handle gracefully
        ```
    """

    def __init__(
        self,
        message: str,
        provider: str = None,
        model: str = None,
        original_error: Exception = None,
    ):
        """
        Initialize LLMProviderError with context.

        Args:
            message (str): Human-readable error message.
            provider (str, optional): Name of the provider (e.g., "groq", "ollama-cloud").
            model (str, optional): Model identifier.
            original_error (Exception, optional): Original exception for debugging.
        """
        self.message = message
        self.provider = provider
        self.model = model
        self.original_error = original_error

        full_message = message
        if provider:
            full_message += f" [Provider: {provider}]"
        if model:
            full_message += f" [Model: {model}]"

        super().__init__(full_message)


class LLMAuthenticationError(LLMProviderError):
    """
    Raised when authentication with the LLM provider fails.

    This includes invalid credentials, expired tokens, unauthorized access, etc.

    Example:
        ```python
        try:
            provider.validate_credentials()
        except LLMAuthenticationError as e:
            print(f"Invalid credentials: {e.message}")
        ```
    """

    def __init__(
        self,
        message: str = "Authentication failed",
        provider: str = None,
        model: str = None,
        original_error: Exception = None,
    ):
        super().__init__(
            message,
            provider=provider,
            model=model,
            original_error=original_error,
        )


class LLMInferenceError(LLMProviderError):
    """
    Raised when an inference request to the LLM fails.

    This includes timeouts, network errors, model errors, etc.

    Example:
        ```python
        try:
            response = provider.inference(prompt)
        except LLMInferenceError as e:
            logger.error(f"Inference failed: {e.message}")
            # Retry or fallback
        ```
    """

    def __init__(
        self,
        message: str = "Inference request failed",
        provider: str = None,
        model: str = None,
        original_error: Exception = None,
    ):
        super().__init__(
            message,
            provider=provider,
            model=model,
            original_error=original_error,
        )
