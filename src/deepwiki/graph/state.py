"""LangGraph state definition for the deepwiki-py documentation generation pipeline.

GraphState replaces Rust's GeneratorContext + Memory system.
LangGraph automatically passes state between nodes, so each node can read
from and write to the shared state dictionary.
"""

from pathlib import Path
from typing import Any, Optional

from typing_extensions import TypedDict


class GraphState(TypedDict, total=False):
    """Shared state for the deepwiki LangGraph pipeline.

    All fields are optional at the TypedDict level (total=False) so that
    nodes only need to provide the keys they produce. LangGraph merges
    partial updates automatically.

    Field groups:
        - Configuration & paths
        - Analysis outputs (structure, code, relationships)
        - Research agent outputs
        - Documentation outputs
        - Runtime / bookkeeping
    """

    # -----------------------------------------------------------------------
    # Configuration & paths
    # -----------------------------------------------------------------------
    config: dict[str, Any]
    """Pipeline configuration (model name, concurrency, flags, etc.)."""

    project_path: Path
    """Absolute path to the project being analyzed."""

    output_path: Path
    """Absolute path where generated documentation will be written."""

    # -----------------------------------------------------------------------
    # Analysis outputs
    # -----------------------------------------------------------------------
    project_structure: dict[str, Any]
    """Serialized ProjectStructure from the structure analysis phase."""

    code_insights: dict[str, Any]
    """Serialized CodeAndDirectoryInsights from the code analysis phase."""

    readme_content: str
    """Raw README content extracted from the project (if any)."""

    relationships: dict[str, Any]
    """Serialized RelationshipAnalysis from the dependency analysis phase."""

    # -----------------------------------------------------------------------
    # Research agent outputs
    # -----------------------------------------------------------------------
    research_system_context: dict[str, Any]
    """Output from the SystemContextResearcher agent."""

    research_domain_modules: dict[str, Any]
    """Output from the DomainModulesDetector agent."""

    research_architecture: str
    """Output from the ArchitectureResearcher agent (architecture narrative)."""

    research_workflow: str
    """Output from the WorkflowResearcher agent (workflow narrative)."""

    research_key_modules: list[dict[str, Any]]
    """Output from the KeyModulesInsight agent (list of KeyModuleReport dicts)."""

    research_boundary: str
    """Output from the BoundaryAnalyzer agent (boundary analysis narrative)."""

    research_database: dict[str, Any]
    """Output from the DatabaseOverviewAnalyzer agent."""

    # -----------------------------------------------------------------------
    # Documentation outputs
    # -----------------------------------------------------------------------
    doc_overview: str
    """Generated overview documentation (Markdown)."""

    doc_architecture: str
    """Generated architecture documentation (Markdown)."""

    doc_workflow: str
    """Generated workflow documentation (Markdown)."""

    doc_key_modules: dict[str, str]
    """Generated key-modules documentation, keyed by module name (Markdown)."""

    doc_boundary: str
    """Generated boundary documentation (Markdown)."""

    doc_database: str
    """Generated database documentation (Markdown)."""

    # -----------------------------------------------------------------------
    # Runtime / bookkeeping
    # -----------------------------------------------------------------------
    timing: dict[str, float]
    """Timing information for each phase, keyed by phase name (seconds)."""

    errors: list[str]
    """Collected error messages from any phase of the pipeline."""

    _llm_client: Any
    """LLM client instance (not serializable; runtime-only)."""

    _cache_manager: Any
    """Cache manager instance (not serializable; runtime-only)."""
