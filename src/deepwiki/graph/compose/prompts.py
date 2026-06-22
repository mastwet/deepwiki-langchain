"""Prompt templates for compose stage editors.

4 editors use LLM: overview, architecture, workflow, key_modules.
2 editors generate directly without LLM: boundary, database.
"""

from __future__ import annotations


# Mermaid safety rules shared by all editors
_MERMAID_RULES = """## Mermaid Diagram Safety Rules (MUST follow):
- Use ASCII-only node IDs: [A-Za-z0-9_]
- Put human-readable text only inside node labels
- Use standard diagram headers: graph TD, graph LR, flowchart TD, sequenceDiagram, erDiagram
- Do not use hidden/zero-width characters or smart quotes"""


def overview_system_prompt() -> str:
    """System prompt for OverviewEditor."""
    return f"""You are a C4 SystemContext documentation expert. Write comprehensive project overview documentation.

{_MERMAID_RULES}

## Output Requirements:
- Write in Markdown format
- Include Mermaid diagrams where appropriate
- Be specific and concrete, avoid vague generalities
- Do not use transition phrases like "In conclusion", "Furthermore", "Moreover"
- Start directly with substantive content"""


def overview_user_prompt(
    system_context: str,
    domain_modules: str,
    readme_content: str,
) -> str:
    """User prompt for OverviewEditor."""
    parts = ["Write a complete C4 SystemContext architecture document.\n"]

    if readme_content:
        parts.append(f"## README\n{readme_content[:2000]}\n")

    parts.append(f"## System Context Research\n{system_context}\n")
    parts.append(f"## Domain Modules Research\n{domain_modules}\n")
    parts.append("""## Recommended Document Structure:
1. Project Introduction — what the project does, its core value proposition
2. Target Users — user personas and their needs
3. System Boundaries — what's in scope and out of scope
4. External System Interactions — integrations with external services
5. System Context Diagram — Mermaid diagram showing system in its environment
6. Technical Architecture Overview — high-level tech stack and patterns

Generate the complete document in Markdown.""")
    return "\n".join(parts)


def architecture_system_prompt() -> str:
    """System prompt for ArchitectureEditor."""
    return f"""You are a C4 architecture documentation expert. Write detailed architecture documentation at the Container level.

{_MERMAID_RULES}

## Output Requirements:
- Write in Markdown format
- Include Mermaid diagrams for architecture views
- Be specific with component names, paths, and responsibilities
- Do not use transition phrases"""


def architecture_user_prompt(
    system_context: str,
    domain_modules: str,
    architecture_research: str,
    workflow_research: str,
) -> str:
    """User prompt for ArchitectureEditor."""
    parts = ["Write comprehensive architecture documentation.\n"]
    parts.append(f"## System Context\n{system_context}\n")
    parts.append(f"## Domain Modules\n{domain_modules}\n")
    parts.append(f"## Architecture Research\n{architecture_research}\n")
    parts.append(f"## Workflow Research\n{workflow_research}\n")
    parts.append("""## Recommended Document Structure:
1. Architecture Overview — overall pattern (MVC, microservices, etc.)
2. System Context — how the system fits in its environment
3. Container View — major containers/services and their responsibilities
4. Component View — key components within each container
5. Key Processes — important internal processes with sequence diagrams
6. Technical Implementation — tech stack details, frameworks, libraries
7. Deployment Architecture — how the system is deployed

Generate the complete document in Markdown.""")
    return "\n".join(parts)


def workflow_system_prompt() -> str:
    """System prompt for WorkflowEditor."""
    return f"""You are a workflow documentation expert. Write detailed workflow documentation with sequence diagrams.

{_MERMAID_RULES}

## Output Requirements:
- Write in Markdown format
- Include Mermaid sequence diagrams and flowcharts
- Document both main flows and error handling paths
- Do not use transition phrases"""


def workflow_user_prompt(
    system_context: str,
    domain_modules: str,
    workflow_research: str,
    code_insights: str,
) -> str:
    """User prompt for WorkflowEditor."""
    parts = ["Write comprehensive workflow documentation.\n"]
    parts.append(f"## System Context\n{system_context}\n")
    parts.append(f"## Domain Modules\n{domain_modules}\n")
    parts.append(f"## Workflow Research\n{workflow_research}\n")
    parts.append(f"## Code Insights\n{code_insights[:3000]}\n")
    parts.append("""## Recommended Document Structure:
1. Workflow Overview — high-level view of all major workflows
2. Main Workflows — detailed documentation of each key workflow with sequence diagrams
3. Flow Coordination and Control — how workflows interact and coordinate
4. Exception Handling and Recovery — error paths and recovery mechanisms
5. Key Process Implementation — technical details of critical processes

Generate the complete document in Markdown.""")
    return "\n".join(parts)


def key_modules_system_prompt() -> str:
    """System prompt for KeyModulesInsightEditor (per-domain)."""
    return """You are a software technical documentation expert. Write detailed module-level documentation.

## Output Requirements:
- Write in Markdown format
- Include Mermaid diagrams for module interactions
- Be specific with function names, file paths, and code patterns
- Do not use transition phrases
- Focus on practical implementation details"""


def key_modules_user_prompt(
    domain_name: str,
    key_module_report: str,
    system_context: str,
    domain_modules: str,
) -> str:
    """User prompt for per-domain KeyModulesInsightEditor."""
    parts = [f"Write detailed technical documentation for the '{domain_name}' module.\n"]
    parts.append(f"## System Context\n{system_context}\n")
    parts.append(f"## Domain Modules\n{domain_modules}\n")
    parts.append(f"## Key Module Research\n{key_module_report}\n")
    parts.append("Generate comprehensive module documentation in Markdown.")
    return "\n".join(parts)
