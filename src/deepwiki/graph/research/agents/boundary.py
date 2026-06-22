"""BoundaryAnalyzer — Agent F (Micro C3/C4).

Identifies and analyzes external system boundaries: CLI commands, API endpoints,
router routes, and configuration. Uses custom prompt content with filtered code insights.
"""

from __future__ import annotations

import logging

from deepwiki.models.code import CodeAndDirectoryInsights, CodePurpose
from deepwiki.models.research import BoundaryAnalysisReport
from deepwiki.models.project import ProjectStructure

from ..prompts import boundary_system_prompt, boundary_user_prompt

logger = logging.getLogger(__name__)

# Code purposes relevant to boundary analysis
_BOUNDARY_PURPOSES = {
    CodePurpose.Controller,
    CodePurpose.Router,
    CodePurpose.Config,
}


def _extract_boundary_insights(
    code_insights: CodeAndDirectoryInsights,
    project_structure: ProjectStructure,
    limit: int = 5000,
) -> str:
    """Extract and format boundary-related code insights.

    Filters files by code_purpose (Controller, Router, Config, Api)
    and by entry-point file names.
    """
    entries = []

    for di in code_insights.directory_insights:
        for fi in di.file_insights:
            is_boundary = (
                fi.code_purpose in _BOUNDARY_PURPOSES
                or fi.code_purpose == CodePurpose.Api
                or fi.name in ("main.py", "main.rs", "main.go", "app.py", "index.ts", "index.js")
                or fi.name.startswith("cli.")
                or fi.name.startswith("server.")
            )
            if is_boundary:
                summary = fi.summary or fi.source_summary or ""
                entries.append(f"[{fi.code_purpose.value}] {fi.file_path}: {summary[:300]}")

    # Sort and limit
    text = "\n".join(entries[:100])
    if len(text) > limit:
        text = text[:limit]
    return text or "(no boundary-related code found)"


async def run_boundary(
    llm_client,
    system_context,
    project_structure: dict,
    code_insights: dict,
    limit: int = 5000,
) -> BoundaryAnalysisReport:
    """Run the BoundaryAnalyzer agent.

    Args:
        llm_client: LLMClient instance.
        system_context: SystemContextReport from Agent A.
        project_structure: Serialized ProjectStructure.
        code_insights: Serialized CodeAndDirectoryInsights.
        limit: Max characters for boundary insights.

    Returns:
        BoundaryAnalysisReport with CLI, API, router boundaries.
    """
    ps = ProjectStructure.model_validate(project_structure)
    ci = CodeAndDirectoryInsights.model_validate(code_insights)

    from deepwiki.utils.formatter import format_structure
    structure_text = format_structure(ps.project_name, ps.root_path, [f.model_dump() for f in ps.files])

    sc_summary = (
        f"Project: {system_context.project_name}\n"
        f"Type: {system_context.project_type.value}\n"
        f"Description: {system_context.project_description}"
    )

    boundary_insights = _extract_boundary_insights(ci, ps, limit)

    system = boundary_system_prompt()
    user = boundary_user_prompt(
        project_name=ps.project_name,
        system_context=sc_summary,
        project_structure=structure_text,
        boundary_insights=boundary_insights,
    )

    logger.info("Running BoundaryAnalyzer...")
    result = await llm_client.extract(
        system=system,
        user=user,
        output_type=BoundaryAnalysisReport,
        cache_scope="research_boundary",
    )
    logger.info(
        "Boundary: %d CLI, %d API, %d router (confidence=%.1f)",
        len(result.cli_boundaries),
        len(result.api_boundaries),
        len(result.router_boundaries),
        result.confidence_score,
    )
    return result
