"""
Unit tests for GroqProvider.

These tests validate that GroqProvider correctly implements the LLMProvider interface,
handles credentials, and performs inference.
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from app.llm import GroqProvider, LLMProviderError, LLMAuthenticationError, LLMInferenceError


class TestGroqProviderInitialization:
    """Test GroqProvider initialization and configuration."""

    def test_groq_provider_init_with_env_vars(self):
        """AC-1: GroqProvider is initialized with env vars."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "test-key", "GROQ_MODEL": "groq/llama-3.1-8b"}):
            with patch("app.llm.groq_provider.LLM"):
                provider = GroqProvider()
                assert provider.api_key == "test-key"
                assert provider.model == "groq/llama-3.1-8b"

    def test_groq_provider_missing_api_key(self):
        """Test that GroqProvider raises error when API key is missing."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(LLMAuthenticationError) as exc_info:
                GroqProvider()
            assert "GROQ_API_KEY" in str(exc_info.value)

    def test_groq_provider_default_model(self):
        """Test that GroqProvider uses default model when not specified."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}, clear=True):
            with patch("app.llm.groq_provider.LLM"):
                provider = GroqProvider()
                assert provider.model == GroqProvider.DEFAULT_MODEL


class TestGroqProviderInterface:
    """Test GroqProvider interface compliance."""

    @pytest.fixture
    def provider(self):
        """Create a GroqProvider instance for testing."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
            with patch("app.llm.groq_provider.LLM") as mock_llm:
                mock_llm.return_value = MagicMock()
                provider = GroqProvider()
                provider._llm = MagicMock()
                return provider

    def test_supports_tool_use(self, provider):
        """AC-2: GroqProvider.supports_tool_use() returns True."""
        assert provider.supports_tool_use() is True

    def test_get_config(self, provider):
        """AC-3: get_config() returns provider configuration."""
        config = provider.get_config()
        assert config["provider"] == "groq"
        assert "model" in config
        assert config["supports_tool_use"] is True

    def test_validate_credentials_valid(self, provider):
        """AC-4: validate_credentials() returns True for valid credentials."""
        assert provider.validate_credentials() is True

    def test_validate_credentials_missing_key(self):
        """Test validate_credentials() with missing API key."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(LLMAuthenticationError):
                provider = GroqProvider()
                provider.validate_credentials()


class TestGroqProviderInference:
    """Test GroqProvider inference functionality."""

    @pytest.fixture
    def provider_with_mock(self):
        """Create a GroqProvider with mocked LLM."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
            with patch("app.llm.groq_provider.LLM"):
                provider = GroqProvider()
                provider._llm = MagicMock()
                return provider

    def test_inference_successful(self, provider_with_mock):
        """AC-5: inference() executes and returns response."""
        provider_with_mock._llm.call.return_value = "Test response"
        result = provider_with_mock.inference("What is 2+2?")
        assert result == "Test response"
        provider_with_mock._llm.call.assert_called_once()

    def test_inference_with_kwargs(self, provider_with_mock):
        """Test inference() passes additional parameters."""
        provider_with_mock._llm.call.return_value = "Response"
        provider_with_mock.inference("Prompt", temperature=0.7, max_tokens=100)
        provider_with_mock._llm.call.assert_called_once_with(
            prompt="Prompt",
            temperature=0.7,
            max_tokens=100
        )

    def test_inference_failure(self, provider_with_mock):
        """Test inference() raises LLMInferenceError on failure."""
        provider_with_mock._llm.call.side_effect = Exception("API Error")
        with pytest.raises(LLMInferenceError):
            provider_with_mock.inference("Prompt")

    def test_inference_uninitialized_llm(self):
        """Test inference() with uninitialized LLM."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
            with patch("app.llm.groq_provider.LLM"):
                provider = GroqProvider()
                provider._llm = None
                with pytest.raises(LLMProviderError):
                    provider.inference("Prompt")


class TestGroqProviderGetLLM:
    """Test GroqProvider.get_llm() method."""

    def test_get_llm_returns_crewal_llm(self):
        """Test that get_llm() returns CrewAI LLM instance."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
            with patch("app.llm.groq_provider.LLM") as mock_llm_class:
                mock_llm = MagicMock()
                mock_llm_class.return_value = mock_llm
                provider = GroqProvider()
                llm = provider.get_llm()
                assert llm is mock_llm

    def test_get_llm_uninitialized(self):
        """Test get_llm() raises error if LLM not initialized."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "test-key"}):
            with patch("app.llm.groq_provider.LLM"):
                provider = GroqProvider()
                provider._llm = None
                with pytest.raises(LLMProviderError):
                    provider.get_llm()
