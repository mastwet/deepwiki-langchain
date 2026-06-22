"""BoundaryEditor — generates boundary documentation directly (no LLM)."""

from __future__ import annotations

import logging

from deepwiki.models.research import BoundaryAnalysisReport

logger = logging.getLogger(__name__)


def run_boundary(
    research_boundary: dict,
) -> str:
    """Generate boundary documentation from BoundaryAnalysisReport.

    This editor does NOT use LLM — it generates Markdown directly
    from the structured research results.

    Args:
        research_boundary: BoundaryAnalysisReport dict.

    Returns:
        Markdown string with boundary documentation.
    """
    report = BoundaryAnalysisReport.model_validate(research_boundary)
    sections = ["# System Boundaries\n"]

    # CLI Boundaries
    if report.cli_boundaries:
        sections.append("## CLI Commands\n")
        for cli in report.cli_boundaries:
            sections.append(f"### `{cli.command}`\n")
            sections.append(f"{cli.description}\n")
            if cli.subcommands:
                sections.append(f"**Subcommands:** {', '.join(cli.subcommands)}\n")
            if cli.flags:
                sections.append(f"**Flags:** {', '.join(cli.flags)}\n")
            if cli.entry_point:
                sections.append(f"**Entry point:** `{cli.entry_point}`\n")
            sections.append("")

    # API Boundaries
    if report.api_boundaries:
        sections.append("## API Endpoints\n")
        for api in report.api_boundaries:
            sections.append(f"### `{api.method} {api.path}`\n")
            sections.append(f"{api.description}\n")
            if api.request_body:
                sections.append(f"**Request:** {api.request_body}\n")
            if api.response_body:
                sections.append(f"**Response:** {api.response_body}\n")
            if api.authentication:
                sections.append(f"**Auth:** {api.authentication}\n")
            if api.entry_point:
                sections.append(f"**Entry point:** `{api.entry_point}`\n")
            sections.append("")

    # Router Boundaries
    if report.router_boundaries:
        sections.append("## Router Boundaries\n")
        for router in report.router_boundaries:
            sections.append(f"### `{router.name}`\n")
            sections.append(f"{router.description}\n")
            if router.routes:
                sections.append(f"**Routes:** {', '.join(router.routes)}\n")
            if router.middleware:
                sections.append(f"**Middleware:** {', '.join(router.middleware)}\n")
            if router.entry_point:
                sections.append(f"**Entry point:** `{router.entry_point}`\n")
            sections.append("")

    # Integration Suggestions
    if report.integration_suggestions:
        sections.append("## Integration Suggestions\n")
        for suggestion in report.integration_suggestions:
            sections.append(f"### {suggestion.target_system}\n")
            sections.append(f"{suggestion.suggestion}\n")
            if suggestion.effort_estimate:
                sections.append(f"**Effort:** {suggestion.effort_estimate}\n")
            if suggestion.benefit:
                sections.append(f"**Benefit:** {suggestion.benefit}\n")
            sections.append("")

    # Overall description
    if report.overall_boundary_description:
        sections.append("## Summary\n")
        sections.append(f"{report.overall_boundary_description}\n")

    sections.append(f"\n*Analysis confidence: {report.confidence_score:.1%}*\n")

    result = "\n".join(sections)
    logger.info("Boundary: %d chars", len(result))
    return result
