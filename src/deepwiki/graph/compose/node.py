"""Compose stage node — orchestrates all 6 documentation editors.

Execution order:
1. OverviewEditor (LLM, sequential)
2. ArchitectureEditor (LLM, sequential)
3. WorkflowEditor (LLM, sequential)
4. KeyModulesInsightEditor (LLM, parallel per-domain)
5. BoundaryEditor (direct, no LLM)
6. DatabaseEditor (direct, no LLM, conditional)
"""

from __future__ import annotations

import logging
import time

from .agents.overview import run_overview
from .agents.architecture import run_architecture
from .agents.workflow import run_workflow
from .agents.key_modules import run_key_modules
from .agents.boundary import run_boundary
from .agents.database import run_database

logger = logging.getLogger(__name__)


async def compose_node(state: dict) -> dict:
    """Stage 3: Generate documentation from research results.

    Runs 6 editors to produce Markdown documentation for each section.
    KeyModulesInsight runs in parallel; Boundary and Database generate directly.

    Args:
        state: Current GraphState dict with research outputs.

    Returns:
        Dict to merge into GraphState with all documentation outputs.
    """
    start = time.time()
    llm_client = state["_llm_client"]
    config = state.get("config", {})
    max_parallels = config.get("max_parallels", 5)

    readme_content = state.get("readme_content", "")
    code_insights = state.get("code_insights", {})
    system_context = state.get("research_system_context", {})
    domain_modules = state.get("research_domain_modules", {})
    architecture_research = state.get("research_architecture", "")
    workflow_research = state.get("research_workflow", "")
    key_modules_research = state.get("research_key_modules", [])
    boundary_research = state.get("research_boundary", {})
    database_research = state.get("research_database")

    logger.info("Starting compose stage...")

    # 1. Overview (LLM)
    doc_overview = await run_overview(
        llm_client, system_context, domain_modules, readme_content,
    )

    # 2. Architecture (LLM)
    doc_architecture = await run_architecture(
        llm_client, system_context, domain_modules,
        architecture_research, workflow_research,
    )

    # 3. Workflow (LLM)
    doc_workflow = await run_workflow(
        llm_client, system_context, domain_modules,
        workflow_research, code_insights,
    )

    # 4. Key Modules (LLM, parallel)
    doc_key_modules = await run_key_modules(
        llm_client, system_context, domain_modules,
        key_modules_research, max_parallels=max_parallels,
    )

    # 5. Boundary (direct, no LLM)
    doc_boundary = run_boundary(boundary_research)

    # 6. Database (direct, no LLM, conditional)
    doc_database = run_database(database_research)

    elapsed = time.time() - start
    logger.info("Compose stage completed in %.2fs", elapsed)

    return {
        "doc_overview": doc_overview,
        "doc_architecture": doc_architecture,
        "doc_workflow": doc_workflow,
        "doc_key_modules": doc_key_modules,
        "doc_boundary": doc_boundary,
        "doc_database": doc_database,
        "timing": {**state.get("timing", {}), "compose": elapsed},
    }
