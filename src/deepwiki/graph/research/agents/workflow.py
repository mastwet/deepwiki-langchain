"""WorkflowResearcher — Agent D (Meso C2).

Analyzes core functional workflows and generates Markdown documentation
with Mermaid diagrams. Uses plain text LLM call (not structured extraction).
"""

from __future__ import annotations

import logging

from deepwiki.utils.formatter import format_insights

from ..prompts import workflow_system_prompt, workflow_user_prompt

logger = logging.getLogger(__name__)


async def run_workflow(
    llm_client,
    system_context,
    domain_modules,
    code_insights: dict,
) -> str:
    """Run the WorkflowResearcher agent.

    Args:
        llm_client: LLMClient instance.
        system_context: SystemContextReport from Agent A.
        domain_modules: DomainModulesReport from Agent B.
        code_insights: Serialized CodeAndDirectoryInsights.

    Returns:
        Workflow documentation as Markdown string.
    """
    from deepwiki.models.code import CodeAndDirectoryInsights

    ci = CodeAndDirectoryInsights.model_validate(code_insights)
    insights_text = format_insights(ci)

    sc_summary = (
        f"Project: {system_context.project_name}\n"
        f"Type: {system_context.project_type.value}\n"
        f"Description: {system_context.project_description}"
    )

    dm_summary_parts = []
    for dm in domain_modules.domain_modules:
        dm_summary_parts.append(f"- {dm.name}: {dm.description}")
    for flow in domain_modules.business_flows:
        dm_summary_parts.append(f"- Flow: {flow.name} — {flow.description}")
    dm_summary = "\n".join(dm_summary_parts) if dm_summary_parts else "(no domain modules identified)"

    system = workflow_system_prompt()
    user = workflow_user_prompt(
        project_name=system_context.project_name,
        system_context=sc_summary,
        domain_modules=dm_summary,
        code_insights=insights_text,
    )

    logger.info("Running WorkflowResearcher...")
    result = await llm_client.prompt(
        system=system,
        user=user,
        cache_scope="research_workflow",
    )
    logger.info("Workflow: %d chars", len(result))
    return result
