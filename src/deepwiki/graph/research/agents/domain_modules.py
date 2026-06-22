"""DomainModulesDetector — Agent B (Meso C2).

Identifies domain modules, their relationships, and business flows.
Requires SystemContextReport from Agent A.
"""

from __future__ import annotations

import logging

from deepwiki.models.research import DomainModulesReport
from deepwiki.utils.formatter import format_insights, format_structure

from ..prompts import domain_modules_system_prompt, domain_modules_user_prompt

logger = logging.getLogger(__name__)


async def run_domain_modules(
    llm_client,
    system_context: SystemContextReport,
    project_structure: dict,
    code_insights: dict,
) -> DomainModulesReport:
    """Run the DomainModulesDetector agent.

    Args:
        llm_client: LLMClient instance.
        system_context: SystemContextReport from Agent A.
        project_structure: Serialized ProjectStructure.
        code_insights: Serialized CodeAndDirectoryInsights.

    Returns:
        DomainModulesReport with domain analysis.
    """
    from deepwiki.models.code import CodeAndDirectoryInsights
    from deepwiki.models.project import ProjectStructure

    ps = ProjectStructure.model_validate(project_structure)
    ci = CodeAndDirectoryInsights.model_validate(code_insights)

    structure_text = format_structure(ps.project_name, ps.root_path, [f.model_dump() for f in ps.files])
    insights_text = format_insights(ci)

    # Format system context as summary
    sc_summary = (
        f"Project: {system_context.project_name}\n"
        f"Type: {system_context.project_type.value}\n"
        f"Description: {system_context.project_description}\n"
        f"Business Value: {system_context.business_value}"
    )

    system = domain_modules_system_prompt()
    user = domain_modules_user_prompt(
        project_name=ps.project_name,
        system_context=sc_summary,
        project_structure=structure_text,
        code_insights=insights_text,
    )

    logger.info("Running DomainModulesDetector...")
    result = await llm_client.extract(
        system=system,
        user=user,
        output_type=DomainModulesReport,
        cache_scope="research_domain_modules",
    )
    logger.info(
        "DomainModules: %d modules, %d relations, %d flows (confidence=%.1f)",
        len(result.domain_modules),
        len(result.domain_relations),
        len(result.business_flows),
        result.confidence_score,
    )
    return result


# Avoid circular import at module level
from deepwiki.models.research import SystemContextReport  # noqa: E402
