"""WorkflowEditor — generates workflow documentation via LLM."""

from __future__ import annotations

import logging

from deepwiki.utils.formatter import format_insights

from ..prompts import workflow_system_prompt, workflow_user_prompt

logger = logging.getLogger(__name__)


async def run_workflow(
    llm_client,
    research_system_context: dict,
    research_domain_modules: dict,
    research_workflow: str,
    code_insights: dict,
) -> str:
    """Generate workflow documentation.

    Args:
        llm_client: LLMClient instance.
        research_system_context: SystemContextReport dict.
        research_domain_modules: DomainModulesReport dict.
        research_workflow: Workflow research text.
        code_insights: Serialized CodeAndDirectoryInsights.

    Returns:
        Markdown string with workflow documentation.
    """
    from deepwiki.models.code import CodeAndDirectoryInsights
    from deepwiki.models.research import DomainModulesReport, SystemContextReport

    sc = SystemContextReport.model_validate(research_system_context)
    dm = DomainModulesReport.model_validate(research_domain_modules)
    ci = CodeAndDirectoryInsights.model_validate(code_insights)

    sc_text = (
        f"Project: {sc.project_name}\n"
        f"Type: {sc.project_type.value}\n"
        f"Description: {sc.project_description}"
    )

    dm_text_parts = []
    for module in dm.domain_modules:
        dm_text_parts.append(f"- {module.name}: {module.description}")
    for flow in dm.business_flows:
        dm_text_parts.append(f"- Flow: {flow.name} — {flow.description}")
    dm_text = "\n".join(dm_text_parts) if dm_text_parts else "(no domain modules)"

    insights_text = format_insights(ci)

    system = workflow_system_prompt()
    user = workflow_user_prompt(
        system_context=sc_text,
        domain_modules=dm_text,
        workflow_research=research_workflow,
        code_insights=insights_text,
    )

    logger.info("Composing workflow documentation...")
    result = await llm_client.prompt(
        system=system,
        user=user,
        cache_scope="compose_workflow",
    )
    logger.info("Workflow: %d chars", len(result))
    return result
