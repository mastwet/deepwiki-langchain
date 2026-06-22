"""KeyModulesInsightEditor — generates per-domain module documentation in parallel."""

from __future__ import annotations

import asyncio
import logging

from deepwiki.models.research import DomainModulesReport, KeyModuleReport, SystemContextReport

from ..prompts import key_modules_system_prompt, key_modules_user_prompt

logger = logging.getLogger(__name__)


async def _generate_domain_doc(
    llm_client,
    domain_name: str,
    key_module_report: KeyModuleReport,
    system_context_text: str,
    domain_modules_text: str,
) -> tuple[str, str]:
    """Generate documentation for a single domain module.

    Returns:
        Tuple of (domain_name, markdown_content).
    """
    report_text = (
        f"Domain: {key_module_report.domain_name}\n"
        f"Key Files: {key_module_report.key_files}\n"
        f"Key Interfaces: {key_module_report.key_interfaces}\n"
        f"Entry Points: {key_module_report.entry_points}\n"
        f"Patterns: {key_module_report.patterns}\n"
        f"Complexity Notes: {key_module_report.complexity_notes}"
    )

    system = key_modules_system_prompt()
    user = key_modules_user_prompt(
        domain_name=domain_name,
        key_module_report=report_text,
        system_context=system_context_text,
        domain_modules=domain_modules_text,
    )

    try:
        result = await llm_client.prompt(
            system=system,
            user=user,
            cache_scope=f"compose_key_module_{domain_name}",
        )
        return domain_name, result
    except Exception as e:
        logger.warning("Failed to compose documentation for domain %s: %s", domain_name, e)
        return domain_name, f"<!-- Documentation generation failed for {domain_name}: {e} -->"


async def run_key_modules(
    llm_client,
    research_system_context: dict,
    research_domain_modules: dict,
    research_key_modules: list[dict],
    max_parallels: int = 5,
) -> dict[str, str]:
    """Generate per-domain module documentation in parallel.

    Args:
        llm_client: LLMClient instance.
        research_system_context: SystemContextReport dict.
        research_domain_modules: DomainModulesReport dict.
        research_key_modules: List of KeyModuleReport dicts.
        max_parallels: Maximum concurrent LLM calls.

    Returns:
        Dict mapping domain_name -> Markdown documentation.
    """
    if not research_key_modules:
        logger.info("No key module reports to compose")
        return {}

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

    logger.info("Composing key module documentation for %d domains (max_parallels=%d)...",
                len(research_key_modules), max_parallels)

    semaphore = asyncio.Semaphore(max_parallels)
    reports = [KeyModuleReport.model_validate(km) for km in research_key_modules]

    async def _bounded(report):
        async with semaphore:
            return await _generate_domain_doc(
                llm_client, report.domain_name, report, sc_text, dm_text,
            )

    tasks = [_bounded(report) for report in reports]
    results = await asyncio.gather(*tasks)

    docs = dict(results)
    logger.info("KeyModules: composed %d domain documents", len(docs))
    return docs
