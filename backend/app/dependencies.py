from .llm.provider import LLMProvider

_llm_provider: LLMProvider = None


def get_llm_provider() -> LLMProvider:
    global _llm_provider
    if _llm_provider is None:
        raise RuntimeError("LLM provider has not been initialized")
    return _llm_provider


def set_llm_provider(provider: LLMProvider) -> None:
    global _llm_provider
    _llm_provider = provider
