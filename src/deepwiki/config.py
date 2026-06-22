"""Configuration models for DeepWiki."""

from __future__ import annotations

import os
from enum import Enum
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class LLMProvider(str, Enum):
    """Supported LLM providers."""

    openai = "openai"
    anthropic = "anthropic"
    deepseek = "deepseek"
    gemini = "gemini"
    ollama = "ollama"
    openrouter = "openrouter"
    mistral = "mistral"


class LLMConfig(BaseModel):
    """LLM configuration."""

    provider: LLMProvider = LLMProvider.openai
    api_key: str = ""
    api_base_url: str = ""
    model_efficient: str = "gpt-4o-mini"
    model_powerful: str = "gpt-4o"
    max_tokens: int = 4096
    temperature: float = 0.7
    max_parallels: int = 5
    tool_concurrency: int = 3


class CacheConfig(BaseModel):
    """Cache configuration."""

    enabled: bool = True
    cache_dir: str = ".deepwiki_cache"
    expire_hours: int = 72


class BoundaryConfig(BaseModel):
    """Boundary/limits configuration."""

    code_insights_limit: int = 5000
    include_source_code: bool = False


class KnowledgeConfig(BaseModel):
    """Knowledge base configuration."""

    local_docs: Optional[str] = None


class Config(BaseSettings):
    """Main configuration for DeepWiki, loaded from YAML or environment."""

    # LLM settings
    llm_provider: LLMProvider = LLMProvider.openai
    api_key: str = ""
    api_base_url: str = ""
    model_efficient: str = "gpt-4o-mini"
    model_powerful: str = "gpt-4o"
    max_tokens: int = 4096
    temperature: float = 0.7
    max_parallels: int = 5
    tool_concurrency: int = 3

    # Cache settings
    cache_enabled: bool = True
    cache_dir: str = ".deepwiki_cache"
    cache_expire_hours: int = 72

    # Boundary settings
    code_insights_limit: int = 5000
    include_source_code: bool = False

    # Knowledge settings
    local_docs: Optional[str] = None

    # Output settings
    language: str = "en"
    project_path: str = "."
    output_path: str = "docs"

    model_config = {"env_prefix": "DEEPWIKI_", "env_file": ".env"}

    @classmethod
    def from_yaml(cls, path: str | Path) -> Config:
        """Load configuration from a YAML file."""
        path = Path(path)
        if not path.exists():
            return cls()

        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        # Flatten nested YAML structure into flat config
        flat: dict = {}

        # LLM section
        llm = data.get("llm", {})
        if llm:
            flat["llm_provider"] = llm.get("provider", cls.model_fields["llm_provider"].default)
            flat["api_key"] = llm.get("api_key", "")
            flat["api_base_url"] = llm.get("api_base_url", "")
            flat["model_efficient"] = llm.get("model_efficient", cls.model_fields["model_efficient"].default)
            flat["model_powerful"] = llm.get("model_powerful", cls.model_fields["model_powerful"].default)
            flat["max_tokens"] = llm.get("max_tokens", cls.model_fields["max_tokens"].default)
            flat["temperature"] = llm.get("temperature", cls.model_fields["temperature"].default)
            flat["max_parallels"] = llm.get("max_parallels", cls.model_fields["max_parallels"].default)
            flat["tool_concurrency"] = llm.get("tool_concurrency", cls.model_fields["tool_concurrency"].default)

        # Cache section
        cache = data.get("cache", {})
        if cache:
            flat["cache_enabled"] = cache.get("enabled", cls.model_fields["cache_enabled"].default)
            flat["cache_dir"] = cache.get("cache_dir", cls.model_fields["cache_dir"].default)
            flat["cache_expire_hours"] = cache.get("expire_hours", cls.model_fields["cache_expire_hours"].default)

        # Boundary section
        boundary = data.get("boundary", {})
        if boundary:
            flat["code_insights_limit"] = boundary.get("code_insights_limit", cls.model_fields["code_insights_limit"].default)
            flat["include_source_code"] = boundary.get("include_source_code", cls.model_fields["include_source_code"].default)

        # Knowledge section
        knowledge = data.get("knowledge", {})
        if knowledge:
            flat["local_docs"] = knowledge.get("local_docs")

        # Top-level settings
        flat["language"] = data.get("language", "en")
        flat["project_path"] = data.get("project_path", ".")
        flat["output_path"] = data.get("output_path", "docs")

        # Filter out None values to let defaults apply
        flat = {k: v for k, v in flat.items() if v is not None}

        return cls(**flat)

    def to_llm_config(self) -> LLMConfig:
        """Convert to LLMConfig model."""
        return LLMConfig(
            provider=self.llm_provider,
            api_key=self.api_key,
            api_base_url=self.api_base_url,
            model_efficient=self.model_efficient,
            model_powerful=self.model_powerful,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            max_parallels=self.max_parallels,
            tool_concurrency=self.tool_concurrency,
        )

    def to_cache_config(self) -> CacheConfig:
        """Convert to CacheConfig model."""
        return CacheConfig(
            enabled=self.cache_enabled,
            cache_dir=self.cache_dir,
            expire_hours=self.cache_expire_hours,
        )

    def to_boundary_config(self) -> BoundaryConfig:
        """Convert to BoundaryConfig model."""
        return BoundaryConfig(
            code_insights_limit=self.code_insights_limit,
            include_source_code=self.include_source_code,
        )

    def to_knowledge_config(self) -> KnowledgeConfig:
        """Convert to KnowledgeConfig model."""
        return KnowledgeConfig(local_docs=self.local_docs)
