"""OverviewEditor — generates project overview documentation via LLM."""

from __future__ import annotations

import logging

from ..prompts import overview_system_prompt, overview_user_prompt

logger = logging.getLogger(__name__)


async def run_overview(
    llm_client,
    research_system_context: dict,
    research_domain_modules: dict,
    readme_content: str,
) -> str:
    """Generate project overview documentation.

    Args:
        llm_client: LLMClient instance.
        research_system_context: SystemContextReport dict.
        research_domain_modules: DomainModulesReport dict.
        readme_content: README text.

    Returns:
        Markdown string with project overview.
    """
    from deepwiki.models.research import DomainModulesReport, SystemContextReport

    sc = SystemContextReport.model_validate(research_system_context)
    dm = DomainModulesReport.model_validate(research_domain_modules)

    sc_text = (
        f"Project: {sc.project_name}\n"
        f"Type: {sc.project_type.value}\n"
        f"Description: {sc.project_description}\n"
        f"Business Value: {sc.business_value}\n"
        f"Target Users: {[u.name for u in sc.target_users]}\n"
        f"External Systems: {[e.name for e in sc.external_systems]}"
    )

    dm_text_parts = []
    for module in dm.domain_modules:
        dm_text_parts.append(f"- {module.name} ({module.domain_type}): {module.description}")
    dm_text = "\n".join(dm_text_parts) if dm_text_parts else "(no domain modules)"

    system = overview_system_prompt()
    user = overview_user_prompt(
        system_context=sc_text,
        domain_modules=dm_text,
        readme_content=readme_content,
    )

    logger.info("Composing overview documentation...")
    result = await llm_client.prompt(
        system=system,
        user=user,
        cache_scope="compose_overview",
    )
    logger.info("Overview: %d chars", len(result))
    return result
