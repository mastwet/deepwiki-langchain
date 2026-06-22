"""LLM provider factory. Maps provider names to LangChain chat models."""

from langchain_core.language_models import BaseChatModel


def create_llm(
    provider: str,
    model: str,
    api_key: str = "",
    api_base_url: str = "",
    temperature: float | None = None,
    max_tokens: int = 4096,
    **kwargs,
) -> BaseChatModel:
    """Create a LangChain chat model based on provider name.

    Supports: openai, anthropic, deepseek, gemini, ollama, openrouter, mistral.
    Falls back to ChatOpenAI for unknown providers.
    """
    provider = provider.lower().strip()
    params: dict = {"model": model}
    if temperature is not None:
        params["temperature"] = temperature
    if max_tokens:
        params["max_tokens"] = max_tokens

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        if api_key:
            params["api_key"] = api_key
        return ChatAnthropic(**params)

    # All OpenAI-compatible providers use ChatOpenAI
    from langchain_openai import ChatOpenAI

    if api_key:
        params["api_key"] = api_key
    if api_base_url:
        params["base_url"] = api_base_url

    if provider == "deepseek":
        params.setdefault("base_url", "https://api.deepseek.com/v1")
        return ChatOpenAI(**params)

    if provider == "ollama":
        params.setdefault("base_url", "http://localhost:11434/v1")
        params["api_key"] = api_key or "ollama"
        return ChatOpenAI(**params)

    if provider == "openrouter":
        params.setdefault("base_url", "https://openrouter.ai/api/v1")
        return ChatOpenAI(**params)

    if provider == "gemini":
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI

            gemini_params: dict = {"model": model}
            if api_key:
                gemini_params["api_key"] = api_key
            if temperature is not None:
                gemini_params["temperature"] = temperature
            return ChatGoogleGenerativeAI(**gemini_params)
        except ImportError:
            # Fallback to OpenAI-compatible endpoint
            params.setdefault("base_url", "https://generativelanguage.googleapis.com/v1beta/openai/")
            return ChatOpenAI(**params)

    if provider == "mistral":
        params.setdefault("base_url", "https://api.mistral.ai/v1")
        return ChatOpenAI(**params)

    # Default: OpenAI
    return ChatOpenAI(**params)
