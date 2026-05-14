"""
Unit tests for OllamaCloudProvider.

These tests validate that OllamaCloudProvider correctly implements the LLMProvider interface,
handles credentials, and performs inference with Ollama Cloud.
"""

import pytest
import os
import base64
from unittest.mock import Mock, patch, MagicMock
from app.llm import OllamaCloudProvider, LLMProviderError, LLMAuthenticationError, LLMInferenceError


class TestOllamaCloudProviderInitialization:
    """Test OllamaCloudProvider initialization and configuration."""

    def test_ollama_provider_init_with_env_vars(self):
        """AC-1: OllamaCloudProvider is initialized with env vars."""
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "testuser",
                "OLLAMA_PASSWORD": "testpass",
                "OLLAMA_MODEL": "deepseek-v3.1:671b",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                provider = OllamaCloudProvider()
                assert provider.username == "testuser"
                assert provider.password == "testpass"
                assert provider.model == "deepseek-v3.1:671b"

    def test_ollama_provider_missing_username(self):
        """Test that OllamaCloudProvider raises error when username is missing."""
        with patch.dict(os.environ, {"OLLAMA_PASSWORD": "pass"}, clear=True):
            with pytest.raises(LLMAuthenticationError) as exc_info:
                OllamaCloudProvider()
            assert "OLLAMA_USERNAME" in str(exc_info.value) or "OLLAMA_PASSWORD" in str(exc_info.value)

    def test_ollama_provider_missing_password(self):
        """Test that OllamaCloudProvider raises error when password is missing."""
        with patch.dict(os.environ, {"OLLAMA_USERNAME": "user"}, clear=True):
            with pytest.raises(LLMAuthenticationError) as exc_info:
                OllamaCloudProvider()
            assert "OLLAMA_PASSWORD" in str(exc_info.value) or "OLLAMA_USERNAME" in str(exc_info.value)

    def test_ollama_provider_default_model(self):
        """Test that OllamaCloudProvider uses default model when not specified."""
        with patch.dict(
            os.environ,
            {"OLLAMA_USERNAME": "user", "OLLAMA_PASSWORD": "pass"},
            clear=True,
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                provider = OllamaCloudProvider()
                assert provider.model == OllamaCloudProvider.DEFAULT_MODEL

    def test_ollama_provider_default_api_url(self):
        """Test that OllamaCloudProvider uses default API URL."""
        with patch.dict(
            os.environ,
            {"OLLAMA_USERNAME": "user", "OLLAMA_PASSWORD": "pass"},
            clear=True,
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                provider = OllamaCloudProvider()
                assert provider.api_url == OllamaCloudProvider.DEFAULT_API_URL


class TestOllamaCloudProviderInterface:
    """Test OllamaCloudProvider interface compliance."""

    @pytest.fixture
    def provider(self):
        """Create an OllamaCloudProvider instance for testing."""
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "testuser",
                "OLLAMA_PASSWORD": "testpass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM") as mock_llm:
                mock_llm.return_value = MagicMock()
                provider = OllamaCloudProvider()
                provider._llm = MagicMock()
                return provider

    def test_supports_tool_use(self, provider):
        """AC-2: OllamaCloudProvider.supports_tool_use() returns True."""
        assert provider.supports_tool_use() is True

    def test_get_config(self, provider):
        """AC-3: get_config() returns provider configuration."""
        config = provider.get_config()
        assert config["provider"] == "ollama-cloud"
        assert "model" in config
        assert config["supports_tool_use"] is True
        assert "api_url" in config
        # Credentials should be masked in config
        assert config.get("username") == "***" or config.get("username") is None

    def test_validate_credentials_valid(self, provider):
        """AC-4: validate_credentials() returns True for valid credentials."""
        assert provider.validate_credentials() is True

    def test_validate_credentials_missing(self):
        """Test validate_credentials() with missing credentials."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(LLMAuthenticationError):
                provider = OllamaCloudProvider()
                provider.validate_credentials()


class TestOllamaCloudProviderInference:
    """Test OllamaCloudProvider inference functionality."""

    @pytest.fixture
    def provider_with_mock(self):
        """Create an OllamaCloudProvider with mocked LLM."""
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "testuser",
                "OLLAMA_PASSWORD": "testpass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                provider = OllamaCloudProvider()
                provider._llm = MagicMock()
                return provider

    def test_inference_successful(self, provider_with_mock):
        """AC-5: inference() executes and returns response."""
        provider_with_mock._llm.call.return_value = "Deepseek response"
        result = provider_with_mock.inference("What is the best stock?")
        assert result == "Deepseek response"
        provider_with_mock._llm.call.assert_called_once()

    def test_inference_with_kwargs(self, provider_with_mock):
        """Test inference() passes additional parameters."""
        provider_with_mock._llm.call.return_value = "Response"
        provider_with_mock.inference("Prompt", temperature=0.8)
        provider_with_mock._llm.call.assert_called_once_with(
            prompt="Prompt",
            temperature=0.8
        )

    def test_inference_failure(self, provider_with_mock):
        """Test inference() raises LLMInferenceError on failure."""
        provider_with_mock._llm.call.side_effect = Exception("WebSocket timeout")
        with pytest.raises(LLMInferenceError):
            provider_with_mock.inference("Prompt")

    def test_inference_uninitialized_llm(self):
        """Test inference() with uninitialized LLM."""
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                provider = OllamaCloudProvider()
                provider._llm = None
                with pytest.raises(LLMProviderError):
                    provider.inference("Prompt")


class TestOllamaCloudProviderGetLLM:
    """Test OllamaCloudProvider.get_llm() method."""

    def test_get_llm_returns_crewal_llm(self):
        """Test that get_llm() returns CrewAI LLM instance."""
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM") as mock_llm_class:
                mock_llm = MagicMock()
                mock_llm_class.return_value = mock_llm
                provider = OllamaCloudProvider()
                llm = provider.get_llm()
                assert llm is mock_llm

    def test_get_llm_uninitialized(self):
        """Test get_llm() raises error if LLM not initialized."""
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                provider = OllamaCloudProvider()
                provider._llm = None
                with pytest.raises(LLMProviderError):
                    provider.get_llm()


class TestOllamaCloudProviderCredentialHandling:
    """Test secure credential handling."""

    def test_credentials_not_in_logs(self):
        """Test that credentials are not exposed in error messages."""
        with patch.dict(os.environ, {"OLLAMA_USERNAME": "secret_user"}, clear=True):
            with pytest.raises(LLMAuthenticationError) as exc_info:
                OllamaCloudProvider()
            # Credentials should not appear in error message
            assert "secret_user" not in str(exc_info.value)
