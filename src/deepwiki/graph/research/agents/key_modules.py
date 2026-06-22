"""KeyModulesInsight — Agent E (Micro C3).

Performs parallel per-domain analysis of key modules.
For each domain module, spawns a concurrent LLM call to analyze its
technical details, producing a KeyModuleReport per domain.
"""

from __future__ import annotations

import asyncio
import logging

from deepwiki.models.code import CodeAndDirectoryInsights
from deepwiki.models.research import DomainModulesReport, KeyModuleReport
from deepwiki.utils.formatter import format_insights

from ..prompts import key_modules_system_prompt, key_modules_user_prompt

logger = logging.getLogger(__name__)


def _filter_insights_for_domain(
    code_insights: CodeAndDirectoryInsights,
    domain_code_paths: list[str],
) -> str:
    """Filter and format code insights relevant to a domain.

    Matches file paths against the domain's code_paths list.
    """
    from deepwiki.models.code import FileInsight

    if not domain_code_paths:
        return format_insights(code_insights)

    matched_files: list[FileInsight] = []
    for di in code_insights.directory_insights:
        for fi in di.file_insights:
            for cp in domain_code_paths:
                if cp in fi.file_path or fi.file_path.startswith(cp):
                    matched_files.append(fi)
                    break

    if not matched_files:
        return "(no matching code insights for this domain)"

    lines = []
    for fi in matched_files:
        summary = fi.summary or fi.source_summary or ""
        lines.append(f"- {fi.file_path}: {summary[:200]}")
    return "\n".join(lines)


def _format_sub_modules(domain) -> str:
    """Format sub-modules for a domain."""
    if not domain.sub_modules:
        return "(no sub-modules identified)"

    lines = []
    for sm in domain.sub_modules:
        paths = ", ".join(sm.code_paths[:5]) if sm.code_paths else ""
        lines.append(f"- {sm.name}: {sm.description}")
        if paths:
            lines.append(f"  Code paths: {paths}")
    return "\n".join(lines)


async def _analyze_domain(
    llm_client,
    domain,
    code_insights: CodeAndDirectoryInsights,
) -> KeyModuleReport | None:
    """Analyze a single domain module.

    Args:
        llm_client: LLMClient instance.
        domain: DomainModule to analyze.
        code_insights: Full code insights for filtering.

    Returns:
        KeyModuleReport or None if analysis fails.
    """
    domain_paths = domain.code_paths
    for sm in domain.sub_modules:
        domain_paths.extend(sm.code_paths)

    insights_text = _filter_insights_for_domain(code_insights, domain_paths)
    sub_modules_text = _format_sub_modules(domain)

    system = key_modules_system_prompt()
    user = key_modules_user_prompt(
        domain_name=domain.name,
        domain_description=domain.description,
        sub_modules=sub_modules_text,
        code_insights=insights_text,
    )

    try:
        result = await llm_client.extract(
            system=system,
            user=user,
            output_type=KeyModuleReport,
            cache_scope=f"research_key_module_{domain.name}",
        )
        result.domain_name = domain.name
        return result
    except Exception as e:
        logger.warning("Failed to analyze domain %s: %s", domain.name, e)
        return None


async def run_key_modules(
    llm_client,
    system_context,
    domain_modules: DomainModulesReport,
    code_insights: dict,
    max_parallels: int = 5,
) -> list[KeyModuleReport]:
    """Run the KeyModulesInsight agent for all domains in parallel.

    Args:
        llm_client: LLMClient instance.
        system_context: SystemContextReport from Agent A.
        domain_modules: DomainModulesReport from Agent B.
        code_insights: Serialized CodeAndDirectoryInsights.
        max_parallels: Maximum concurrent LLM calls.

    Returns:
        List of KeyModuleReport, one per successfully analyzed domain.
    """
    ci = CodeAndDirectoryInsights.model_validate(code_insights)

    if not domain_modules.domain_modules:
        logger.info("No domain modules to analyze")
        return []

    logger.info("Running KeyModulesInsight for %d domains (max_parallels=%d)...",
                len(domain_modules.domain_modules), max_parallels)

    # Run with concurrency limit
    semaphore = asyncio.Semaphore(max_parallels)

    async def _bounded_analyze(domain):
        async with semaphore:
            return await _analyze_domain(llm_client, domain, ci)

    tasks = [_bounded_analyze(domain) for domain in domain_modules.domain_modules]
    results = await asyncio.gather(*tasks)

    # Filter out None results (failed analyses)
    reports = [r for r in results if r is not None]
    logger.info("KeyModules: %d/%d domains analyzed successfully",
                len(reports), len(domain_modules.domain_modules))
    return reports
