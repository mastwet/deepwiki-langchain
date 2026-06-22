"""DatabaseEditor — generates database documentation directly (no LLM)."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def run_database(
    research_database: dict | None,
) -> str:
    """Generate database documentation from DatabaseOverviewReport.

    This editor does NOT use LLM — it generates Markdown directly
    from the structured research results.

    Args:
        research_database: DatabaseOverviewReport dict, or None.

    Returns:
        Markdown string with database documentation.
    """
    if research_database is None:
        return "# Database\n\nNo database structures detected in this project.\n"

    from deepwiki.models.research import DatabaseOverviewReport

    report = DatabaseOverviewReport.model_validate(research_database)
    sections = ["# Database Documentation\n"]

    # Summary
    sections.append("## Overview\n")
    if report.project_name:
        sections.append(f"**Project:** {report.project_name}\n")
    if report.database_type:
        sections.append(f"**Database Type:** {report.database_type}\n")
    if report.description:
        sections.append(f"{report.description}\n")

    sections.append("\n| Metric | Count |\n|--------|-------|\n")
    sections.append(f"| Tables | {len(report.tables)} |\n")
    sections.append(f"| Views | {len(report.views)} |\n")
    sections.append(f"| Stored Procedures | {len(report.stored_procedures)} |\n")
    sections.append(f"| Functions | {len(report.functions)} |\n")
    sections.append(f"| Relationships | {len(report.table_relationships)} |\n")
    sections.append(f"| Data Flows | {len(report.data_flows)} |\n")
    sections.append("")

    # Tables
    if report.tables:
        sections.append("## Tables\n")
        for table in report.tables:
            sections.append(f"### `{table.name}`\n")
            if table.description:
                sections.append(f"{table.description}\n")
            if table.columns:
                sections.append("| Column | Type | Nullable | Primary Key | Default |\n")
                sections.append("|--------|------|----------|-------------|--------|\n")
                for col in table.columns:
                    nullable = "✓" if col.is_nullable else ""
                    pk = "✓" if col.is_primary_key else ""
                    default = col.default_value or ""
                    sections.append(f"| {col.name} | {col.data_type} | {nullable} | {pk} | {default} |\n")
            if table.indexes:
                sections.append(f"\n**Indexes:** {', '.join(table.indexes)}\n")
            sections.append("")

    # Views
    if report.views:
        sections.append("## Views\n")
        for view in report.views:
            sections.append(f"### `{view.name}`\n")
            if view.description:
                sections.append(f"{view.description}\n")
            if view.referenced_tables:
                sections.append(f"**Referenced Tables:** {', '.join(view.referenced_tables)}\n")
            if view.query_summary:
                sections.append(f"**Query:** {view.query_summary}\n")
            sections.append("")

    # Stored Procedures
    if report.stored_procedures:
        sections.append("## Stored Procedures\n")
        for proc in report.stored_procedures:
            sections.append(f"### `{proc.name}`\n")
            if proc.description:
                sections.append(f"{proc.description}\n")
            if proc.parameters:
                sections.append(f"**Parameters:** {', '.join(proc.parameters)}\n")
            if proc.returns:
                sections.append(f"**Returns:** {proc.returns}\n")
            sections.append("")

    # Functions
    if report.functions:
        sections.append("## Functions\n")
        for func in report.functions:
            sections.append(f"### `{func.name}`\n")
            if func.description:
                sections.append(f"{func.description}\n")
            if func.parameters:
                sections.append(f"**Parameters:** {', '.join(func.parameters)}\n")
            if func.return_type:
                sections.append(f"**Returns:** {func.return_type}\n")
            sections.append("")

    # Table Relationships
    if report.table_relationships:
        sections.append("## Table Relationships\n")
        sections.append("```mermaid\nerDiagram\n")
        for rel in report.table_relationships:
            sections.append(f"    {rel.from_table} ||--o{{ {rel.to_table} : \"{rel.relationship_type}\"\n")
        sections.append("```\n\n")
        sections.append("| From | To | Type | Key |\n")
        sections.append("|------|-----|------|-----|\n")
        for rel in report.table_relationships:
            sections.append(f"| {rel.from_table} | {rel.to_table} | {rel.relationship_type} | {rel.foreign_key} |\n")
        sections.append("")

    # Data Flows
    if report.data_flows:
        sections.append("## Data Flows\n")
        for flow in report.data_flows:
            sections.append(f"### {flow.name}\n")
            if flow.description:
                sections.append(f"{flow.description}\n")
            sections.append(f"**Source:** {flow.source_table} → **Destination:** {flow.destination_table}\n")
            if flow.transformation:
                sections.append(f"**Transformation:** {flow.transformation}\n")
            sections.append("")

    # Schema Summary
    if report.schema_summary:
        sections.append("## Schema Summary\n")
        sections.append(f"{report.schema_summary}\n")

    sections.append(f"\n*Analysis confidence: {report.confidence_score:.1%}*\n")

    result = "\n".join(sections)
    logger.info("Database: %d chars", len(result))
    return result
