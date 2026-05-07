"""
Utility functions for LLM provider module.

This module provides helper functions for validation, logging, and configuration.
"""

import logging
from typing import Optional, Dict, Any
import re

logger = logging.getLogger(__name__)


def mask_credentials(value: str, visible_chars: int = 4) -> str:
    """
    Mask sensitive credential strings for safe logging.

    Args:
        value (str): The credential string to mask.
        visible_chars (int): Number of characters to show at the end.

    Returns:
        str: Masked credential (e.g., "***abc123" for "sk-abc123").

    Example:
        ```python
        api_key = "sk-1234567890"
        masked = mask_credentials(api_key, visible_chars=4)
        # Returns: "***567890"
        ```
    """
    if not value or len(value) <= visible_chars:
        return "***"

    return f"***{value[-visible_chars:]}"


def validate_groq_credentials(api_key: Optional[str] = None) -> bool:
    """
    Validate Groq API key format.

    Args:
        api_key (str, optional): API key to validate.

    Returns:
        bool: True if API key appears valid.

    Note:
        This only validates format. Real validation happens during first API call.
    """
    if not api_key:
        return False

    # Groq API keys typically start with 'gsk-'
    # This is a basic format check, not authentication
    if api_key.startswith("gsk-") and len(api_key) > 20:
        return True

    # Also accept other formats for compatibility
    if len(api_key) > 10:
        return True

    return False


def validate_ollama_credentials(
    username: Optional[str] = None,
    password: Optional[str] = None,
) -> bool:
    """
    Validate Ollama Cloud credentials format.

    Args:
        username (str, optional): Ollama Cloud username.
        password (str, optional): Ollama Cloud password.

    Returns:
        bool: True if both username and password are provided and non-empty.

    Note:
        This only validates format. Real validation happens during first API call.
    """
    return bool(username and password and len(username) > 0 and len(password) > 0)


def log_credentials_validation(
    provider: str, valid: bool, credentials_found: Dict[str, bool]
):
    """
    Log credential validation status safely (without exposing sensitive data).

    Args:
        provider (str): Provider name (e.g., "groq", "ollama-cloud").
        valid (bool): Whether credentials are valid.
        credentials_found (Dict[str, bool]): Dict of credentials found (e.g., {"api_key": True}).
    """
    found_str = ", ".join(
        [f"{k}={'found' if v else 'missing'}" for k, v in credentials_found.items()]
    )
    status = "valid" if valid else "invalid"
    logger.info(f"{provider} credentials: {status} ({found_str})")


def safe_log_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a safe version of config dict for logging (masks sensitive values).

    Args:
        config (Dict[str, Any]): Configuration dictionary.

    Returns:
        Dict[str, Any]: Config with sensitive values masked.

    Example:
        ```python
        config = {
            "provider": "groq",
            "api_key": "sk-123456789",
            "model": "llama-3.1-8b"
        }
        safe = safe_log_config(config)
        # Returns: {"provider": "groq", "api_key": "***456789", "model": "..."}
        ```
    """
    sensitive_keys = {"api_key", "password", "secret", "token"}

    safe_config = {}
    for key, value in config.items():
        if key in sensitive_keys and isinstance(value, str):
            safe_config[key] = mask_credentials(value)
        else:
            safe_config[key] = value

    return safe_config
