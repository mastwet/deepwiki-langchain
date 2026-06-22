"""Research stage node — orchestrates all 7 research agents sequentially.

Execution order (strictly sequential due to data dependencies):
1. SystemContextResearcher (Agent A, C1) — no deps
2. DomainModulesDetector (Agent B, C2) — depends on A
3. ArchitectureResearcher (Agent C, C2) — depends on A+B
4. WorkflowResearcher (Agent D, C2) — depends on A+B
5. KeyModulesInsight (Agent E, C3) — depends on A+B (parallel per-domain)
6. BoundaryAnalyzer (Agent F, C3/C4) — depends on A
7. DatabaseOverviewAnalyzer (Agent G) — conditional, no research deps
"""

from __future__ import annotations

import logging
import time

from .agents.system_context import run_system_context
from .agents.domain_modules import run_domain_modules
from .agents.architecture import run_architecture
from .agents.workflow import run_workflow
from .agents.key_modules import run_key_modules
from .agents.boundary import run_boundary
from .agents.database import run_database, has_database_files

logger = logging.getLogger(__name__)


async def research_node(state: dict) -> dict:
    """Stage 2: Run research agents to analyze the project.

    Executes 7 research agents sequentially, each building on previous results.
    Results are stored in state for the compose stage.

    Args:
        state: Current GraphState dict with preprocess outputs.

    Returns:
        Dict to merge into GraphState with all research outputs.
    """
    start = time.time()
    llm_client = state["_llm_client"]
    config = state.get("config", {})
    max_parallels = config.get("max_parallels", 5)

    project_structure = state.get("project_structure", {})
    code_insights = state.get("code_insights", {})
    readme_content = state.get("readme_content", "")

    logger.info("Starting research stage...")

    # Agent A: System Context (Macro C1)
    system_context = await run_system_context(
        llm_client, project_structure, code_insights, readme_content,
    )

    # Agent B: Domain Modules (Meso C2)
    domain_modules = await run_domain_modules(
        llm_client, system_context, project_structure, code_insights,
    )

    # Agent C: Architecture (Meso C2)
    architecture = await run_architecture(
        llm_client, system_context, domain_modules, project_structure,
    )

    # Agent D: Workflow (Meso C2)
    workflow = await run_workflow(
        llm_client, system_context, domain_modules, code_insights,
    )

    # Agent E: Key Modules (Micro C3, parallel per-domain)
    key_modules = await run_key_modules(
        llm_client, system_context, domain_modules, code_insights,
        max_parallels=max_parallels,
    )

    # Agent F: Boundary Analysis (Micro C3/C4)
    boundary = await run_boundary(
        llm_client, system_context, project_structure, code_insights,
    )

    # Agent G: Database Overview (conditional)
    from deepwiki.models.code import CodeAndDirectoryInsights
    from deepwiki.models.project import ProjectStructure
    ps = ProjectStructure.model_validate(project_structure)
    ci = CodeAndDirectoryInsights.model_validate(code_insights)

    database = None
    if has_database_files(ps, ci):
        database = await run_database(llm_client, project_structure, code_insights)

    elapsed = time.time() - start
    logger.info("Research stage completed in %.2fs", elapsed)

    result = {
        "research_system_context": system_context.model_dump(),
        "research_domain_modules": domain_modules.model_dump(),
        "research_architecture": architecture,
        "research_workflow": workflow,
        "research_key_modules": [km.model_dump() for km in key_modules],
        "research_boundary": boundary.model_dump(),
        "timing": {**state.get("timing", {}), "research": elapsed},
    }

    if database is not None:
        result["research_database"] = database.model_dump()

    return result
