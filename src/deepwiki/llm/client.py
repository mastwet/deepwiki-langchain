"""LLM client with caching support for deepwiki-py."""

import logging
from typing import Type, TypeVar

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel

from deepwiki.cache.manager import CacheManager

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class LLMClient:
    """Wraps a LangChain ChatModel with transparent caching."""

    def __init__(self, model: BaseChatModel, cache: CacheManager) -> None:
        self.model = model
        self.cache = cache

    async def prompt(self, system: str, user: str, cache_scope: str = "") -> str:
        """Send a prompt and get a text response, with caching.

        Args:
            system: System message content.
            user: User message content.
            cache_scope: Optional category prefix for cache isolation.

        Returns:
            The LLM's text response.
        """
        cache_key = f"{system}\n---\n{user}"
        category = cache_scope or "llm_prompt"

        # Check cache
        cached = self.cache.get(category, cache_key)
        if cached is not None:
            logger.debug("LLM prompt cache hit (scope=%s)", cache_scope)
            if isinstance(cached, dict) and "content" in cached:
                return cached["content"]
            return str(cached)

        # Call model
        messages = [
            SystemMessage(content=system),
            HumanMessage(content=user),
        ]

        response = await self.model.ainvoke(messages)
        result = response.content if isinstance(response.content, str) else str(response.content)

        # Cache result
        self.cache.set(category, cache_key, {"content": result})
        return result

    async def extract(
        self, system: str, user: str, output_type: Type[T], cache_scope: str = ""
    ) -> T:
        """Send a prompt and get a structured Pydantic response, with caching.

        Args:
            system: System message content.
            user: User message content.
            output_type: Pydantic model class for structured output.
            cache_scope: Optional category prefix for cache isolation.

        Returns:
            Parsed instance of output_type.
        """
        cache_key = f"{system}\n---\n{user}\n---\n{output_type.__name__}"
        category = cache_scope or "llm_extract"

        # Check cache
        cached = self.cache.get(category, cache_key)
        if cached is not None:
            logger.debug("LLM extract cache hit (scope=%s, type=%s)", cache_scope, output_type.__name__)
            if isinstance(cached, dict):
                return output_type.model_validate(cached)
            return output_type.model_validate_json(str(cached))

        # Call model with structured output
        structured_model = self.model.with_structured_output(output_type)

        messages = [
            SystemMessage(content=system),
            HumanMessage(content=user),
        ]

        result = await structured_model.ainvoke(messages)

        # Cache result (serialize Pydantic model)
        cache_data = result.model_dump()
        self.cache.set(category, cache_key, cache_data)
        return result
