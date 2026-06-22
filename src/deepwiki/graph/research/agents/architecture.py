"""ArchitectureResearcher — Agent C (Meso C2).

Analyzes system architecture based on SystemContext and DomainModules results.
Produces plain Markdown text with Mermaid diagrams.
"""

from __future__ import annotations

import logging

from deepwiki.utils.formatter import format_structure

from ..prompts import architecture_system_prompt, architecture_user_prompt

logger = logging.getLogger(__name__)


async def run_architecture(
    llm_client,
    system_context,
    domain_modules,
    project_structure: dict,
) -> str:
    """Run the ArchitectureResearcher agent.

    Args:
        llm_client: LLMClient instance.
        system_context: SystemContextReport from Agent A.
        domain_modules: DomainModulesReport from Agent B.
        project_structure: Serialized ProjectStructure.

    Returns:
        Architecture documentation as Markdown string.
    """
    from deepwiki.models.project import ProjectStructure

    ps = ProjectStructure.model_validate(project_structure)
    structure_text = format_structure(ps.project_name, ps.root_path, [f.model_dump() for f in ps.files])

    sc_summary = (
        f"Project: {system_context.project_name}\n"
        f"Type: {system_context.project_type.value}\n"
        f"Description: {system_context.project_description}\n"
        f"Business Value: {system_context.business_value}"
    )

    dm_summary_parts = []
    for dm in domain_modules.domain_modules:
        dm_summary_parts.append(f"- {dm.name} ({dm.domain_type}): {dm.description}")
    dm_summary = "\n".join(dm_summary_parts) if dm_summary_parts else "(no domain modules identified)"

    system = architecture_system_prompt()
    user = architecture_user_prompt(
        project_name=ps.project_name,
        system_context=sc_summary,
        domain_modules=dm_summary,
        project_structure=structure_text,
    )

    logger.info("Running ArchitectureResearcher...")
    result = await llm_client.prompt(
        system=system,
        user=user,
        cache_scope="research_architecture",
    )
    logger.info("Architecture: %d chars", len(result))
    return result
