"""ArchitectureEditor — generates architecture documentation via LLM."""

from __future__ import annotations

import logging

from ..prompts import architecture_system_prompt, architecture_user_prompt

logger = logging.getLogger(__name__)


async def run_architecture(
    llm_client,
    research_system_context: dict,
    research_domain_modules: dict,
    research_architecture: str,
    research_workflow: str,
) -> str:
    """Generate architecture documentation.

    Args:
        llm_client: LLMClient instance.
        research_system_context: SystemContextReport dict.
        research_domain_modules: DomainModulesReport dict.
        research_architecture: Architecture research text.
        research_workflow: Workflow research text.

    Returns:
        Markdown string with architecture documentation.
    """
    from deepwiki.models.research import DomainModulesReport, SystemContextReport

    sc = SystemContextReport.model_validate(research_system_context)
    dm = DomainModulesReport.model_validate(research_domain_modules)

    sc_text = (
        f"Project: {sc.project_name}\n"
        f"Type: {sc.project_type.value}\n"
        f"Description: {sc.project_description}\n"
        f"Business Value: {sc.business_value}"
    )

    dm_text_parts = []
    for module in dm.domain_modules:
        dm_text_parts.append(f"- {module.name} ({module.domain_type}): {module.description}")
    dm_text = "\n".join(dm_text_parts) if dm_text_parts else "(no domain modules)"

    system = architecture_system_prompt()
    user = architecture_user_prompt(
        system_context=sc_text,
        domain_modules=dm_text,
        architecture_research=research_architecture,
        workflow_research=research_workflow,
    )

    logger.info("Composing architecture documentation...")
    result = await llm_client.prompt(
        system=system,
        user=user,
        cache_scope="compose_architecture",
    )
    logger.info("Architecture: %d chars", len(result))
    return result
