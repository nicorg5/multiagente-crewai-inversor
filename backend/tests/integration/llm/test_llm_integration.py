"""
Integration tests for LLM provider system.

These tests validate end-to-end functionality of the LLM provider system,
including factory creation, agent initialization, and provider switching.
"""

import pytest
import os
from unittest.mock import patch, MagicMock
from app.llm.factory import LLMProviderFactory
from app.llm import GroqProvider, OllamaCloudProvider, LLMProviderError, LLMAuthenticationError
from app.crew.agents import InvestmentAgents


class TestLLMProviderFactory:
    """Test LLMProviderFactory functionality."""

    def test_factory_create_groq_provider(self):
        """AC-1: Factory creates Groq provider when LLM_PROVIDER=groq."""
        with patch.dict(os.environ, {"LLM_PROVIDER": "groq", "GROQ_API_KEY": "test-key"}):
            with patch("app.llm.groq_provider.LLM"):
                provider = LLMProviderFactory.create_provider("groq")
                assert isinstance(provider, GroqProvider)
                assert provider.get_config()["provider"] == "groq"

    def test_factory_create_ollama_cloud_provider(self):
        """AC-2: Factory creates Ollama Cloud provider when LLM_PROVIDER=ollama-cloud."""
        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "ollama-cloud",
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                provider = LLMProviderFactory.create_provider("ollama-cloud")
                assert isinstance(provider, OllamaCloudProvider)
                assert provider.get_config()["provider"] == "ollama-cloud"

    def test_factory_default_provider(self):
        """Test that factory defaults to groq if LLM_PROVIDER not set."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "key"}, clear=True):
            with patch("app.llm.groq_provider.LLM"):
                provider = LLMProviderFactory.create_provider()
                assert isinstance(provider, GroqProvider)

    def test_factory_invalid_provider(self):
        """Test that factory raises error for unknown provider."""
        with pytest.raises(LLMProviderError) as exc_info:
            LLMProviderFactory.create_provider("unknown-provider")
        assert "unknown" in str(exc_info.value).lower()

    def test_factory_authentication_error(self):
        """Test that factory propagates authentication errors."""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(LLMAuthenticationError):
                LLMProviderFactory.create_provider("groq")

    def test_factory_list_available_providers(self):
        """Test that factory can list available providers."""
        providers = LLMProviderFactory.list_available_providers()
        assert "groq" in providers
        assert "ollama-cloud" in providers

    def test_factory_get_provider_info(self):
        """Test that factory provides provider information."""
        info = LLMProviderFactory.get_provider_info("groq")
        assert info["name"] == "Groq API"
        assert "required_env_vars" in info
        assert "GROQ_API_KEY" in info["required_env_vars"]


class TestAgentInitializationWithProvider:
    """Test that agents correctly initialize with different providers."""

    def test_agents_with_groq_provider(self):
        """AC-3: Agents initialize with Groq provider."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "key"}):
            with patch("app.llm.groq_provider.LLM") as mock_llm:
                mock_llm.return_value = MagicMock()
                provider = GroqProvider()
                agents = InvestmentAgents(llm_provider=provider)

                researcher = agents.market_researcher()
                analyst = agents.financial_analyst()
                strategist = agents.investment_strategist()

                # All agents should have been created
                assert researcher is not None
                assert analyst is not None
                assert strategist is not None

    def test_agents_with_ollama_provider(self):
        """AC-4: Agents initialize with Ollama Cloud provider."""
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM") as mock_llm:
                mock_llm.return_value = MagicMock()
                provider = OllamaCloudProvider()
                agents = InvestmentAgents(llm_provider=provider)

                researcher = agents.market_researcher()
                analyst = agents.financial_analyst()
                strategist = agents.investment_strategist()

                assert researcher is not None
                assert analyst is not None
                assert strategist is not None

    def test_agents_require_provider(self):
        """Test that agents cannot be created without provider."""
        with pytest.raises(ValueError):
            InvestmentAgents(llm_provider=None)


class TestProviderSwitching:
    """Test switching between providers."""

    def test_switch_from_groq_to_ollama(self):
        """AC-5: Can switch from Groq to Ollama Cloud provider."""
        # Create with Groq
        with patch.dict(os.environ, {"GROQ_API_KEY": "key"}):
            with patch("app.llm.groq_provider.LLM"):
                groq_provider = GroqProvider()
                assert groq_provider.get_config()["provider"] == "groq"

        # Create with Ollama
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                ollama_provider = OllamaCloudProvider()
                assert ollama_provider.get_config()["provider"] == "ollama-cloud"

    def test_provider_config_reflects_model(self):
        """Test that provider config reflects the correct model."""
        with patch.dict(
            os.environ,
            {
                "GROQ_MODEL": "groq/llama-3.3-70b-versatile",
                "GROQ_API_KEY": "key",
            },
        ):
            with patch("app.llm.groq_provider.LLM"):
                provider = GroqProvider()
                config = provider.get_config()
                assert "llama-3.3-70b" in config["model"]


class TestProviderInferenceIntegration:
    """Test inference with different providers."""

    def test_groq_provider_inference_integration(self):
        """AC-6: Groq provider can perform inference."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "key"}):
            with patch("app.llm.groq_provider.LLM") as mock_llm_class:
                mock_llm = MagicMock()
                mock_llm.call.return_value = "Analysis result"
                mock_llm_class.return_value = mock_llm

                provider = GroqProvider()
                result = provider.inference("Analyze stock AAPL")
                assert result == "Analysis result"

    def test_ollama_provider_inference_integration(self):
        """AC-7: Ollama provider can perform inference."""
        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM") as mock_llm_class:
                mock_llm = MagicMock()
                mock_llm.call.return_value = "Deep analysis"
                mock_llm_class.return_value = mock_llm

                provider = OllamaCloudProvider()
                result = provider.inference("Analyze market trends")
                assert result == "Deep analysis"


class TestProviderConsistency:
    """Test that all providers maintain consistent interface."""

    def test_both_providers_support_tool_use(self):
        """Test that both providers claim to support tool use."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "key"}):
            with patch("app.llm.groq_provider.LLM"):
                groq = GroqProvider()
                assert groq.supports_tool_use() is True

        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                ollama = OllamaCloudProvider()
                assert ollama.supports_tool_use() is True

    def test_both_providers_have_config(self):
        """Test that both providers have valid get_config()."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "key"}):
            with patch("app.llm.groq_provider.LLM"):
                groq = GroqProvider()
                config = groq.get_config()
                assert "provider" in config
                assert "model" in config

        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                ollama = OllamaCloudProvider()
                config = ollama.get_config()
                assert "provider" in config
                assert "model" in config

    def test_both_providers_validate_credentials(self):
        """Test that both providers can validate credentials."""
        with patch.dict(os.environ, {"GROQ_API_KEY": "key"}):
            with patch("app.llm.groq_provider.LLM"):
                groq = GroqProvider()
                assert groq.validate_credentials() is True

        with patch.dict(
            os.environ,
            {
                "OLLAMA_USERNAME": "user",
                "OLLAMA_PASSWORD": "pass",
            },
        ):
            with patch("app.llm.ollama_cloud_provider.LLM"):
                ollama = OllamaCloudProvider()
                assert ollama.validate_credentials() is True
