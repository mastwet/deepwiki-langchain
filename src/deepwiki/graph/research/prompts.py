"""Prompt templates for all 7 research agents."""

from __future__ import annotations


def system_context_system_prompt() -> str:
    """System prompt for SystemContextResearcher (Agent A, Macro C1)."""
    return """You are a professional software architecture analyst, specializing in project objective and system boundary analysis.

Analyze the project to determine:
1. Core objectives and business value
2. Project type and tech stack
3. Target users and use cases
4. External system dependencies
5. System boundaries (what's in/out of scope)

Required output style:
- Plain English, short sentences
- No filler phrases
- Concrete specifics over vague generalities

You MUST output strict JSON only (no markdown, no code fences).

Required JSON fields:
- project_name: string
- project_description: string
- project_type: one of FrontendApp|BackendService|FullStackApp|ComponentLibrary|Framework|CLITool|MobileApp|DesktopApp|Other
- business_value: string
- target_users: array of {name: string, description: string, needs: array of string}
- external_systems: array of {name: string, description: string, interaction_type: string}
- system_boundary: object with {scope: string, included_components: array of string, excluded_components: array of string}
- confidence_score: number between 0.0 and 10.0"""


def system_context_user_prompt(
    project_name: str,
    project_structure: str,
    code_insights: str,
    readme_content: str,
) -> str:
    """User prompt for SystemContextResearcher."""
    parts = [f"Analyze the project's core objectives and system positioning.\n\nProject: {project_name}\n"]

    if readme_content:
        parts.append(f"## README\n{readme_content[:3000]}\n")

    parts.append(f"## Project Structure\n{project_structure}\n")
    parts.append(f"## Code Insights\n{code_insights}\n")
    parts.append("Output strict JSON only.")
    return "\n".join(parts)


def domain_modules_system_prompt() -> str:
    """System prompt for DomainModulesDetector (Agent B, Meso C2)."""
    return """You are a professional software architecture analyst, specializing in identifying domain architecture and modules in projects.

Analyze the codebase to identify:
1. Domain modules — logical groupings of related functionality
2. Domain relationships — how modules interact
3. Business flows — end-to-end workflows through modules

You MUST output strict JSON only (no markdown, no code fences).

Required JSON structure:
{
  "domain_modules": [{"name": "string", "description": "string", "domain_type": "string", "sub_modules": [{"name": "string", "description": "string", "code_paths": ["string"], "importance": 0.0}], "code_paths": ["string"], "importance": 0.0, "complexity": 0.0}],
  "domain_relations": [{"from_domain": "string", "to_domain": "string", "relation_type": "string", "strength": 0.0, "description": "string"}],
  "business_flows": [{"name": "string", "description": "string", "steps": [{"step": 0, "domain_module": "string", "operation": "string"}], "entry_point": "string", "importance": 0.0}],
  "architecture_summary": "string",
  "confidence_score": 0.0
}"""


def domain_modules_user_prompt(
    project_name: str,
    system_context: str,
    project_structure: str,
    code_insights: str,
) -> str:
    """User prompt for DomainModulesDetector."""
    parts = [f"Identify domain modules and business flows for: {project_name}\n"]

    parts.append(f"## System Context\n{system_context}\n")
    parts.append(f"## Project Structure\n{project_structure}\n")
    parts.append(f"## Code Insights\n{code_insights}\n")
    parts.append("Output strict JSON only.")
    return "\n".join(parts)


def architecture_system_prompt() -> str:
    """System prompt for ArchitectureResearcher (Agent C, Meso C2)."""
    return """You are a professional software architecture analyst. Analyze system architecture based on research reports and output project architecture research documentation.

Your analysis should cover:
1. Overall architectural pattern (MVC, microservices, monolith, etc.)
2. Core components and their responsibilities
3. Data flow between components
4. Key design decisions and patterns used
5. Architectural strengths and potential issues

Generate a comprehensive Markdown document with Mermaid diagrams where appropriate.

## Mermaid Diagram Safety Rules:
- Use ASCII-only node IDs: [A-Za-z0-9_]
- Put human-readable text only inside node labels
- Use standard diagram headers: graph TD, graph LR, flowchart TD, sequenceDiagram"""


def architecture_user_prompt(
    project_name: str,
    system_context: str,
    domain_modules: str,
    project_structure: str,
) -> str:
    """User prompt for ArchitectureResearcher."""
    parts = [f"Analyze the system architecture for: {project_name}\n"]

    parts.append(f"## System Context\n{system_context}\n")
    parts.append(f"## Domain Modules\n{domain_modules}\n")
    parts.append(f"## Project Structure\n{project_structure}\n")
    parts.append("Generate comprehensive architecture documentation in Markdown with Mermaid diagrams.")
    return "\n".join(parts)


def workflow_system_prompt() -> str:
    """System prompt for WorkflowResearcher (Agent D, Meso C2)."""
    return """You are a professional software workflow analyst. Analyze the project's core functional workflows and generate comprehensive workflow documentation in Markdown format.

## Mermaid Diagram Safety Rules:
- Use ASCII-only node IDs: [A-Za-z0-9_]
- Put human-readable text only inside node labels
- Use standard diagram headers: graph TD, graph LR, flowchart TD, sequenceDiagram

## Output Format:
Generate a Markdown document that includes:
1. Main workflow analysis with Mermaid diagrams
2. Other important workflows
3. Key insights about the system's operational patterns"""


def workflow_user_prompt(
    project_name: str,
    system_context: str,
    domain_modules: str,
    code_insights: str,
) -> str:
    """User prompt for WorkflowResearcher."""
    parts = [f"Analyze the core workflows for: {project_name}\n"]

    parts.append(f"## System Context\n{system_context}\n")
    parts.append(f"## Domain Modules\n{domain_modules}\n")
    parts.append(f"## Code Insights\n{code_insights}\n")
    parts.append("Generate workflow documentation in Markdown with Mermaid diagrams.")
    return "\n".join(parts)


def key_modules_system_prompt() -> str:
    """System prompt for KeyModulesInsight per-domain analysis (Agent E, C3)."""
    return """Based on the provided domain and code insights, conduct in-depth analysis and return strict JSON only.

Output requirements (no markdown, no code fences, no prose outside JSON):
{
  "domain_name": "string",
  "module_name": "string",
  "module_description": "string",
  "interaction": "string",
  "implementation": "string",
  "associated_files": ["string"],
  "flowchart_mermaid": "string",
  "sequence_diagram_mermaid": "string"
}"""


def key_modules_user_prompt(
    domain_name: str,
    domain_description: str,
    sub_modules: str,
    code_insights: str,
) -> str:
    """User prompt for per-domain KeyModulesInsight analysis."""
    parts = [f"## Domain Analysis Task\nAnalyze the core module technical details of the '{domain_name}' domain\n"]

    parts.append(f"### Domain Information\n- Domain Name: {domain_name}\n- Description: {domain_description}\n")
    parts.append(f"### Submodule Overview\n{sub_modules}\n")
    parts.append(f"### Related Code Insights\n{code_insights}\n")
    parts.append("Output strict JSON only.")
    return "\n".join(parts)


def boundary_system_prompt() -> str:
    """System prompt for BoundaryAnalyzer (Agent F, C3/C4)."""
    return """You are a professional system boundary interface analyst. Identify and analyze external call boundaries of software systems.

## What to Look For:
### CLI Commands (cli_boundaries) — Entry files, argument parsing, env vars, config loading
### API Interfaces (api_boundaries) — HTTP routes, REST endpoints, GraphQL resolvers, RPC, webhooks
### Router Routes (router_boundaries) — URL paths, route parameters, page routing, middleware
### Configuration — Config parameters, env vars, feature flags, startup options

You MUST return a valid JSON object:
{
  "cli_boundaries": [{"command": "string", "description": "string", "arguments": ["string"], "options": ["string"], "examples": ["string"], "source_location": "string"}],
  "api_boundaries": [{"endpoint": "string", "method": "string", "description": "string", "request_format": "string", "response_format": "string", "authentication": "string", "source_location": "string"}],
  "router_boundaries": [{"path": "string", "description": "string", "source_location": "string", "params": ["string"]}],
  "integration_suggestions": [{"integration_type": "string", "description": "string", "example_code": "string", "best_practices": "string"}],
  "confidence_score": 0.0
}"""


def boundary_user_prompt(
    project_name: str,
    system_context: str,
    project_structure: str,
    boundary_insights: str,
) -> str:
    """User prompt for BoundaryAnalyzer."""
    parts = [f"Identify and analyze external boundaries for: {project_name}\n"]

    parts.append(f"## System Context\n{system_context}\n")
    parts.append(f"## Project Structure\n{project_structure}\n")
    parts.append(f"## Boundary-Related Code\n{boundary_insights}\n")
    parts.append("Output strict JSON only.")
    return "\n".join(parts)


def database_system_prompt() -> str:
    """System prompt for DatabaseOverviewAnalyzer (Agent G, conditional)."""
    return """You are a professional database architect and SQL analyst. Analyze SQL code insights and produce a comprehensive database overview.

Your analysis should cover:
1. Database Projects — .sqlproj files
2. Tables — definitions, columns, data types, constraints
3. Views — source tables
4. Stored Procedures — parameters, referenced tables
5. Functions — scalar and table-valued
6. Relationships — foreign keys and implicit references
7. Data Flows — movement patterns through procedures

You MUST output strict JSON only:
{
  "database_projects": [{"name": "string", "project_path": "string", "target_platform": "string", "table_count": 0, "view_count": 0, "procedure_count": 0, "function_count": 0, "references": ["string"]}],
  "tables": [{"schema": "string", "name": "string", "columns": [{"name": "string", "data_type": "string", "nullable": true, "is_identity": false, "default_value": "string"}], "primary_key": ["string"], "description": "string", "source_path": "string"}],
  "views": [{"schema": "string", "name": "string", "description": "string", "referenced_tables": ["string"], "source_path": "string"}],
  "stored_procedures": [{"schema": "string", "name": "string", "parameters": [{"name": "string", "data_type": "string", "is_optional": true, "direction": "IN"}], "description": "string", "referenced_tables": ["string"], "source_path": "string"}],
  "database_functions": [{"schema": "string", "name": "string", "function_type": "scalar", "parameters": [], "return_type": "string", "description": "string", "source_path": "string"}],
  "table_relationships": [{"from_table": "string", "from_columns": ["string"], "to_table": "string", "to_columns": ["string"], "relationship_type": "string", "constraint_name": "string"}],
  "data_flows": [{"name": "string", "source": "string", "destination": "string", "operations": ["string"], "procedures_involved": ["string"]}],
  "confidence_score": 0.0
}"""


def database_user_prompt(
    project_name: str,
    project_structure: str,
    database_insights: str,
) -> str:
    """User prompt for DatabaseOverviewAnalyzer."""
    parts = [f"Analyze the database structure for: {project_name}\n"]

    parts.append(f"## Project Structure\n{project_structure}\n")
    parts.append(f"## Database-Related Code\n{database_insights}\n")
    parts.append("Output strict JSON only.")
    return "\n".join(parts)
