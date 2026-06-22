"""Preprocessing stage node — orchestrates scanning, analysis, and LLM calls."""

from __future__ import annotations

import logging
import time
from pathlib import Path

from deepwiki.models.code import (
    CodeAndDirectoryInsights,
    CodePurpose,
    DirectoryInsight,
    FileInsight,
)
from deepwiki.models.project import ProjectStructure
from deepwiki.models.relationship import RelationshipAnalysis
from deepwiki.parsers.manager import ParserManager

from .prompts import (
    ScoredDirectories,
    directory_scoring_system_prompt,
    directory_scoring_user_prompt,
    relationship_analysis_system_prompt,
    relationship_analysis_user_prompt,
)
from .scanner import extract_readme, scan_project_structure
from deepwiki.utils.formatter import format_insights, format_structure

logger = logging.getLogger(__name__)


async def analyze_code_files(
    project_path: Path,
    project_structure: ProjectStructure,
    parser_manager: ParserManager,
) -> CodeAndDirectoryInsights:
    """Parse every file with ParserManager, extract interfaces and dependencies.

    Args:
        project_path: Absolute path to the project root.
        project_structure: Scanned project structure with directory/file info.
        parser_manager: ParserManager instance for code analysis.

    Returns:
        CodeAndDirectoryInsights with per-directory and per-file analysis.
    """
    directory_insights: list[DirectoryInsight] = []

    for dossier in project_structure.directories:
        file_insights: list[FileInsight] = []

        for file_info in dossier.files:
            full_path = project_path / file_info.path
            try:
                content = full_path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue

            # Extract via ParserManager
            deps = parser_manager.extract_dependencies(full_path, content)
            interfaces = parser_manager.extract_interfaces(full_path, content)
            complexity = parser_manager.calculate_complexity(content)

            # Build summary from parser output
            dep_count = len(deps)
            iface_count = len(interfaces)
            loc = complexity.get("lines_of_code", 0)
            summary = f"{iface_count} interfaces, {dep_count} deps, {loc} LOC"

            file_insights.append(FileInsight(
                name=file_info.name,
                file_path=file_info.path,
                code_purpose=CodePurpose.Other,
                importance_score=file_info.importance_score,
                summary=summary,
                source_summary=summary,
            ))

        directory_insights.append(DirectoryInsight(
            name=dossier.name,
            path=dossier.path,
            purpose=dossier.purpose,
            file_insights=file_insights,
        ))

    return CodeAndDirectoryInsights(directory_insights=directory_insights)


async def score_directories(
    llm_client,
    project_structure: ProjectStructure,
    readme_content: str,
) -> None:
    """Use LLM to classify directory purposes and importance scores.

    Modifies project_structure.directories in-place with LLM-assigned scores.

    Args:
        llm_client: LLMClient instance for LLM calls.
        project_structure: ProjectStructure to update.
        readme_content: README text for project context.
    """
    tree_text = format_structure(
        project_structure.project_name,
        project_structure.root_path,
        [f.model_dump() for f in project_structure.files],
    )
    system = directory_scoring_system_prompt()
    user = directory_scoring_user_prompt(
        project_name=project_structure.project_name,
        readme_excerpt=readme_content,
        directory_tree=tree_text,
    )

    scored: ScoredDirectories = await llm_client.extract(
        system=system,
        user=user,
        output_type=ScoredDirectories,
        cache_scope="preprocess_score",
    )

    # Merge LLM scores back into project_structure.directories
    score_map = {d.path: d for d in scored.directories}
    for dossier in project_structure.directories:
        if dossier.path in score_map:
            sd = score_map[dossier.path]
            dossier.purpose = sd.purpose
            dossier.importance_score = sd.importance_score
            dossier.description = sd.description


async def analyze_relationships(
    llm_client,
    project_name: str,
    readme_content: str,
    project_structure: ProjectStructure,
    code_insights: CodeAndDirectoryInsights,
) -> RelationshipAnalysis:
    """Use LLM to identify cross-module dependencies.

    Args:
        llm_client: LLMClient instance for LLM calls.
        project_name: Name of the project.
        readme_content: README text for context.
        project_structure: Scanned project structure.
        code_insights: Code analysis results.

    Returns:
        RelationshipAnalysis with identified dependencies.
    """
    tree_text = format_structure(
        project_name,
        project_structure.root_path,
        [f.model_dump() for f in project_structure.files],
    )
    insights_text = format_insights(code_insights)

    system = relationship_analysis_system_prompt()
    user = relationship_analysis_user_prompt(
        project_name=project_name,
        readme_excerpt=readme_content,
        directory_tree=tree_text,
        insights_summary=insights_text,
    )

    return await llm_client.extract(
        system=system,
        user=user,
        output_type=RelationshipAnalysis,
        cache_scope="preprocess_rels",
    )


async def preprocess_node(state: dict) -> dict:
    """Stage 1: Scan codebase, extract structure and code insights.

    Orchestrates 5 sequential steps:
    1. Scan project filesystem structure
    2. Extract README content
    3. Analyze all code files with tree-sitter parsers
    4. LLM-based directory scoring
    5. LLM-based relationship analysis

    Args:
        state: Current GraphState dict.

    Returns:
        Dict to merge into GraphState with project_structure, code_insights,
        readme_content, relationships, and timing.
    """
    start = time.time()
    project_path = Path(state["project_path"])
    llm_client = state["_llm_client"]

    logger.info("Starting preprocessing for: %s", project_path)

    # 1. Scan filesystem
    logger.info("Scanning project structure...")
    project_structure = scan_project_structure(project_path)
    logger.info("Found %d files in %d directories",
                project_structure.total_files, project_structure.total_directories)

    # 2. Extract README
    readme_content = extract_readme(project_path)
    if readme_content:
        logger.info("README found (%d chars)", len(readme_content))

    # 3. Parse all code files
    logger.info("Analyzing code files...")
    parser_manager = ParserManager()
    code_insights = await analyze_code_files(
        project_path, project_structure, parser_manager
    )
    logger.info("Analyzed %d directories", len(code_insights.directory_insights))

    # 4. LLM: score directories
    logger.info("Scoring directories via LLM...")
    await score_directories(llm_client, project_structure, readme_content)

    # 5. LLM: analyze relationships
    logger.info("Analyzing relationships via LLM...")
    relationships = await analyze_relationships(
        llm_client,
        project_structure.project_name,
        readme_content,
        project_structure,
        code_insights,
    )

    elapsed = time.time() - start
    logger.info("Preprocessing completed in %.2fs", elapsed)

    return {
        "project_structure": project_structure.model_dump(),
        "code_insights": code_insights.model_dump(),
        "readme_content": readme_content,
        "relationships": relationships.model_dump(),
        "timing": {**state.get("timing", {}), "preprocess": elapsed},
    }
