"""Summary report generation."""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


def generate_summary(
    output_path: Path,
    project_name: str,
    language: str,
    timing: dict[str, float],
    doc_files: list[Path],
    research_system_context: dict | None = None,
) -> str:
    """Generate a summary report of the documentation generation.

    Args:
        output_path: Output directory path.
        project_name: Name of the documented project.
        language: Language code used.
        timing: Timing information per phase.
        doc_files: List of generated documentation files.
        research_system_context: Optional system context for project info.

    Returns:
        Summary report as Markdown string.
    """
    total_time = sum(timing.values())
    file_count = len(doc_files)

    sections = [
        "# Documentation Generation Summary\n",
        f"**Project:** {project_name}\n",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
        f"**Language:** {language}\n",
        f"**Output:** {output_path}\n",
    ]

    # Project info from research
    if research_system_context:
        project_type = research_system_context.get("project_type", "")
        description = research_system_context.get("project_description", "")
        if project_type:
            sections.append(f"**Project Type:** {project_type}\n")
        if description:
            sections.append(f"**Description:** {description}\n")

    sections.append("\n## Generated Files\n")
    sections.append("| # | File | Size |\n")
    sections.append("|---|------|------|\n")

    for i, f in enumerate(doc_files, 1):
        try:
            size = f.stat().st_size
            size_str = f"{size:,} bytes"
        except OSError:
            size_str = "unknown"
        rel_path = f.relative_to(output_path) if f.is_relative_to(output_path) else f.name
        sections.append(f"| {i} | `{rel_path}` | {size_str} |\n")

    sections.append(f"\n**Total files:** {file_count}\n")

    sections.append("\n## Timing\n")
    sections.append("| Phase | Duration |\n")
    sections.append("|-------|----------|\n")

    phase_names = {
        "preprocess": "Preprocessing",
        "research": "Research",
        "compose": "Compose",
        "output": "Output",
    }

    for phase, duration in timing.items():
        name = phase_names.get(phase, phase)
        sections.append(f"| {name} | {duration:.2f}s |\n")

    sections.append(f"| **Total** | **{total_time:.2f}s** |\n")

    result = "\n".join(sections)
    logger.info("Summary: %d chars", len(result))
    return result
