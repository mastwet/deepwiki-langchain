"""Output stage node — writes docs to disk, fixes Mermaid, generates summary."""

from __future__ import annotations

import logging
import time
from pathlib import Path

from .fixer import fix_mermaid_in_files
from .summary import generate_summary
from .writer import write_docs

logger = logging.getLogger(__name__)


async def output_node(state: dict) -> dict:
    """Stage 4: Write documentation to disk.

    Writes all generated documentation to the output directory,
    optionally fixes Mermaid diagrams, and generates a summary report.

    Args:
        state: Current GraphState dict with compose outputs.

    Returns:
        Dict to merge into GraphState with output metadata.
    """
    start = time.time()
    output_path = Path(state["output_path"])
    config = state.get("config", {})
    language = config.get("language", "en")
    project_name = config.get("project_name", "unknown")

    # Extract documentation from state
    doc_overview = state.get("doc_overview", "")
    doc_architecture = state.get("doc_architecture", "")
    doc_workflow = state.get("doc_workflow", "")
    doc_key_modules = state.get("doc_key_modules", {})
    doc_boundary = state.get("doc_boundary", "")
    doc_database = state.get("doc_database", "")
    timing = state.get("timing", {})
    research_system_context = state.get("research_system_context")

    logger.info("Starting output stage...")

    # 1. Write documentation files
    doc_files = write_docs(
        output_path=output_path,
        language=language,
        doc_overview=doc_overview,
        doc_architecture=doc_architecture,
        doc_workflow=doc_workflow,
        doc_key_modules=doc_key_modules,
        doc_boundary=doc_boundary,
        doc_database=doc_database,
    )
    logger.info("Wrote %d documentation files", len(doc_files))

    # 2. Fix Mermaid diagrams (optional, graceful degradation)
    fix_mermaid_in_files(doc_files)

    # 3. Generate summary report
    summary = generate_summary(
        output_path=output_path,
        project_name=project_name,
        language=language,
        timing=timing,
        doc_files=doc_files,
        research_system_context=research_system_context,
    )

    # Write summary
    summary_path = output_path / "summary.md"
    summary_path.write_text(summary, encoding="utf-8")
    logger.info("Wrote summary: %s", summary_path)

    elapsed = time.time() - start
    logger.info("Output stage completed in %.2fs", elapsed)

    return {
        "timing": {**timing, "output": elapsed},
    }
