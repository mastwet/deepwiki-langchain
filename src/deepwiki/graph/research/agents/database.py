"""DatabaseOverviewAnalyzer — Agent G (conditional).

Analyzes database-related code insights. Only executed when database files
are detected in the project (SQL files, DAO patterns, database directories).
"""

from __future__ import annotations

import logging

from deepwiki.models.code import CodeAndDirectoryInsights, CodePurpose
from deepwiki.models.project import ProjectStructure
from deepwiki.models.research import DatabaseOverviewReport

from ..prompts import database_system_prompt, database_user_prompt

logger = logging.getLogger(__name__)


def has_database_files(project_structure: ProjectStructure, code_insights: CodeAndDirectoryInsights) -> bool:
    """Check if the project contains database-related files.

    Args:
        project_structure: Parsed ProjectStructure.
        code_insights: Parsed CodeAndDirectoryInsights.

    Returns:
        True if database files are detected.
    """
    # Check directories
    for d in project_structure.directories:
        if "database" in d.name.lower() or "db" in d.name.lower():
            return True

    # Check files
    db_extensions = {"sql", "sqlproj"}
    for f in project_structure.files:
        if f.extension in db_extensions:
            return True

    # Check code purposes
    for di in code_insights.directory_insights:
        for fi in di.file_insights:
            if fi.code_purpose in (CodePurpose.Database,):
                return True

    return False


def _extract_database_insights(
    code_insights: CodeAndDirectoryInsights,
    limit: int = 50000,
) -> str:
    """Extract and format database-related code insights.

    Filters files by code_purpose (Database, Dao) and SQL extensions.
    """
    entries = []

    for di in code_insights.directory_insights:
        for fi in di.file_insights:
            is_db = (
                fi.code_purpose == CodePurpose.Database
                or fi.file_path.endswith((".sql", ".sqlproj"))
            )
            if is_db:
                summary = fi.summary or fi.source_summary or ""
                if len(summary) > 10000:
                    summary = summary[:10000]
                entries.append(f"[{fi.code_purpose.value}] {fi.file_path}: {summary[:500]}")

    text = "\n".join(entries[:50])
    if len(text) > limit:
        text = text[:limit]
    return text or "(no database-related code found)"


async def run_database(
    llm_client,
    project_structure: dict,
    code_insights: dict,
) -> DatabaseOverviewReport | None:
    """Run the DatabaseOverviewAnalyzer agent.

    Only executes if database files are detected. Returns None otherwise.

    Args:
        llm_client: LLMClient instance.
        project_structure: Serialized ProjectStructure.
        code_insights: Serialized CodeAndDirectoryInsights.

    Returns:
        DatabaseOverviewReport or None if no database files found.
    """
    ps = ProjectStructure.model_validate(project_structure)
    ci = CodeAndDirectoryInsights.model_validate(code_insights)

    if not has_database_files(ps, ci):
        logger.info("No database files detected, skipping DatabaseOverviewAnalyzer")
        return None

    from deepwiki.utils.formatter import format_structure
    structure_text = format_structure(ps.project_name, ps.root_path, [f.model_dump() for f in ps.files])

    db_insights = _extract_database_insights(ci)

    system = database_system_prompt()
    user = database_user_prompt(
        project_name=ps.project_name,
        project_structure=structure_text,
        database_insights=db_insights,
    )

    logger.info("Running DatabaseOverviewAnalyzer...")
    result = await llm_client.extract(
        system=system,
        user=user,
        output_type=DatabaseOverviewReport,
        cache_scope="research_database",
    )
    logger.info(
        "Database: %d tables, %d views, %d procedures (confidence=%.1f)",
        len(result.tables),
        len(result.views),
        len(result.stored_procedures),
        result.confidence_score,
    )
    return result
