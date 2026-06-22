"""Prompt templates for LLM-based preprocessing analysis."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from deepwiki.models.project import DirectoryPurpose


class ScoredDirectory(BaseModel):
    """LLM response model for a single scored directory."""

    model_config = ConfigDict(populate_by_name=True)

    path: str = Field(..., description="Relative path of the directory")
    purpose: DirectoryPurpose = Field(
        DirectoryPurpose.Other, description="Classified purpose"
    )
    importance_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Importance score 0.0-1.0"
    )
    description: str = Field("", description="Brief description of the directory")


class ScoredDirectories(BaseModel):
    """LLM response model containing a list of scored directories."""

    model_config = ConfigDict(populate_by_name=True)

    directories: list[ScoredDirectory] = Field(
        default_factory=list, description="Scored directories"
    )


def directory_scoring_system_prompt() -> str:
    """System prompt for scoring directory importance."""
    return """You are a software architecture analyst. Your task is to evaluate directories in a project and classify them by purpose and importance.

For each directory, determine:
1. **Purpose** — one of: Core, Config, Api, Database, Frontend, Test, Tool, Docs, Build, Other
2. **Importance score** — 0.0 to 1.0, where:
   - 0.8-1.0: Critical business logic, main entry points, core APIs
   - 0.5-0.8: Important supporting modules, key utilities
   - 0.2-0.5: Standard code, configuration, tests
   - 0.0-0.2: Generated files, minor utilities, build artifacts

You MUST respond with valid JSON matching this schema:
{"directories": [{"path": "string", "purpose": "Core|Config|Api|...", "importance_score": 0.0-1.0, "description": "string"}]}

Rate EVERY directory listed. Use the exact path shown."""


def directory_scoring_user_prompt(
    project_name: str,
    readme_excerpt: str,
    directory_tree: str,
) -> str:
    """User prompt with project context for directory scoring."""
    parts = [f"Project: {project_name}\n"]

    if readme_excerpt:
        # Truncate README for the prompt
        excerpt = readme_excerpt[:2000]
        parts.append(f"README excerpt:\n{excerpt}\n")

    parts.append(f"Directory structure:\n{directory_tree}")
    parts.append("\nRate the importance of each directory. Output valid JSON only.")
    return "\n".join(parts)


def relationship_analysis_system_prompt() -> str:
    """System prompt for analyzing inter-module relationships."""
    return """You are a software architecture analyst. Your task is to identify the core dependency relationships between modules/directories in a project.

Analyze the directory structure and code insights to produce:
1. **core_dependencies** — list of dependency edges between modules

For each dependency, specify:
- "from": source module/directory name
- "to": target module/directory name
- "dependency_type": one of Import, FunctionCall, Inheritance, Composition, DataFlow, Module
- "description": brief explanation (optional)

You MUST respond with valid JSON matching this schema:
{"core_dependencies": [{"from": "string", "to": "string", "dependency_type": "Import|FunctionCall|Inheritance|Composition|DataFlow|Module", "description": "string"}]}

Focus on the most important cross-module relationships. Omit trivial or self-referential dependencies."""


def relationship_analysis_user_prompt(
    project_name: str,
    readme_excerpt: str,
    directory_tree: str,
    insights_summary: str,
) -> str:
    """User prompt with project context for relationship analysis."""
    parts = [f"Project: {project_name}\n"]

    if readme_excerpt:
        excerpt = readme_excerpt[:2000]
        parts.append(f"README excerpt:\n{excerpt}\n")

    parts.append(f"Directory structure:\n{directory_tree}\n")
    parts.append(f"Code insights:\n{insights_summary}\n")
    parts.append("Identify the key cross-module dependencies. Output valid JSON only.")
    return "\n".join(parts)
