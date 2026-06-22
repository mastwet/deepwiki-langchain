"""SystemContextResearcher — Agent A (Macro C1).

Analyzes project objectives, tech stack, target users, and system boundaries.
Produces a SystemContextReport via structured LLM extraction.
"""

from __future__ import annotations

import logging

from deepwiki.models.research import SystemContextReport
from deepwiki.utils.formatter import format_insights, format_structure

from ..prompts import system_context_system_prompt, system_context_user_prompt

logger = logging.getLogger(__name__)


async def run_system_context(
    llm_client,
    project_structure: dict,
    code_insights: dict,
    readme_content: str,
) -> SystemContextReport:
    """Run the SystemContextResearcher agent.

    Args:
        llm_client: LLMClient instance.
        project_structure: Serialized ProjectStructure.
        code_insights: Serialized CodeAndDirectoryInsights.
        readme_content: README text.

    Returns:
        SystemContextReport with project analysis.
    """
    from deepwiki.models.code import CodeAndDirectoryInsights
    from deepwiki.models.project import ProjectStructure

    ps = ProjectStructure.model_validate(project_structure)
    ci = CodeAndDirectoryInsights.model_validate(code_insights)

    structure_text = format_structure(ps.project_name, ps.root_path, [f.model_dump() for f in ps.files])
    insights_text = format_insights(ci)

    system = system_context_system_prompt()
    user = system_context_user_prompt(
        project_name=ps.project_name,
        project_structure=structure_text,
        code_insights=insights_text,
        readme_content=readme_content,
    )

    logger.info("Running SystemContextResearcher...")
    result = await llm_client.extract(
        system=system,
        user=user,
        output_type=SystemContextReport,
        cache_scope="research_system_context",
    )
    logger.info("SystemContext: %s (confidence=%.1f)", result.project_name, result.confidence_score)
    return result
