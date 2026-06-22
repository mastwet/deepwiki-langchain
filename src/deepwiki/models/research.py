"""Pydantic data models for research agent outputs."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class AgentType(str, Enum):
    """Types of research agents in the deepwiki pipeline."""

    SystemContextResearcher = "SystemContextResearcher"
    DomainModulesDetector = "DomainModulesDetector"
    ArchitectureResearcher = "ArchitectureResearcher"
    WorkflowResearcher = "WorkflowResearcher"
    KeyModulesInsight = "KeyModulesInsight"
    BoundaryAnalyzer = "BoundaryAnalyzer"
    DatabaseOverviewAnalyzer = "DatabaseOverviewAnalyzer"


class ProjectType(str, Enum):
    """Classification of project types."""

    FrontendApp = "FrontendApp"
    BackendService = "BackendService"
    FullStackApp = "FullStackApp"
    ComponentLibrary = "ComponentLibrary"
    Framework = "Framework"
    CLITool = "CLITool"
    MobileApp = "MobileApp"
    DesktopApp = "DesktopApp"
    Other = "Other"


# ---------------------------------------------------------------------------
# System Context Models
# ---------------------------------------------------------------------------


class UserPersona(BaseModel):
    """Describes a target user persona for the project."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Name or label for this persona")
    description: str = Field("", description="Description of who this user is")
    needs: list[str] = Field(
        default_factory=list, description="Key needs or goals of this persona"
    )


class ExternalSystem(BaseModel):
    """An external system that the project interacts with."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Name of the external system")
    description: str = Field("", description="Description of the external system")
    interaction_type: str = Field(
        "", description="How the project interacts with this system (API, SDK, CLI, etc.)"
    )


class SystemBoundary(BaseModel):
    """Defines the boundary/scope of the system under analysis."""

    model_config = ConfigDict(populate_by_name=True)

    scope: str = Field("", description="Description of the system's scope")
    included_components: list[str] = Field(
        default_factory=list, description="Components within the system boundary"
    )
    excluded_components: list[str] = Field(
        default_factory=list, description="Components explicitly outside the boundary"
    )


class SystemContextReport(BaseModel):
    """Report from the SystemContextResearcher agent."""

    model_config = ConfigDict(populate_by_name=True)

    project_name: str = Field("", description="Name of the project")
    project_description: str = Field(
        "", description="High-level description of what the project does"
    )
    project_type: ProjectType = Field(
        ProjectType.Other, description="Classification of the project type"
    )
    business_value: str = Field(
        "", description="Business value or purpose of the project"
    )
    target_users: list[UserPersona] = Field(
        default_factory=list, description="Target user personas"
    )
    external_systems: list[ExternalSystem] = Field(
        default_factory=list, description="External systems the project interacts with"
    )
    system_boundary: Optional[SystemBoundary] = Field(
        None, description="System boundary definition"
    )
    confidence_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Confidence in this analysis"
    )


# ---------------------------------------------------------------------------
# Domain Module Models
# ---------------------------------------------------------------------------


class SubModule(BaseModel):
    """A sub-module within a domain module."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Name of the sub-module")
    description: str = Field("", description="Description of the sub-module's purpose")
    code_paths: list[str] = Field(
        default_factory=list, description="Paths to relevant source files"
    )
    key_functions: list[str] = Field(
        default_factory=list, description="Key functions or methods in this sub-module"
    )
    importance: float = Field(
        0.0, ge=0.0, le=1.0, description="Importance score between 0 and 1"
    )


class DomainModule(BaseModel):
    """A domain module identified in the project."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Name of the domain module")
    description: str = Field("", description="Description of the domain module")
    domain_type: str = Field(
        "", description="Type or category of the domain (e.g. Auth, Payment, User)"
    )
    sub_modules: list[SubModule] = Field(
        default_factory=list, description="Sub-modules within this domain"
    )
    code_paths: list[str] = Field(
        default_factory=list, description="Top-level code paths for this domain"
    )
    importance: float = Field(
        0.0, ge=0.0, le=1.0, description="Importance score between 0 and 1"
    )
    complexity: float = Field(
        0.0, ge=0.0, le=1.0, description="Complexity score between 0 and 1"
    )


class DomainRelation(BaseModel):
    """A relationship between two domain modules."""

    model_config = ConfigDict(populate_by_name=True)

    from_domain: str = Field(
        ..., description="Source domain module name"
    )
    to_domain: str = Field(
        ..., description="Target domain module name"
    )
    relation_type: str = Field(
        "", description="Type of relationship (depends_on, calls, shares_data, etc.)"
    )
    strength: float = Field(
        0.0, ge=0.0, le=1.0, description="Strength of the relationship"
    )
    description: str = Field(
        "", description="Description of the relationship"
    )


# ---------------------------------------------------------------------------
# Business Flow Models
# ---------------------------------------------------------------------------


class BusinessFlowStep(BaseModel):
    """A single step in a business flow."""

    model_config = ConfigDict(populate_by_name=True)

    step: int = Field(..., ge=1, description="Step number in the flow")
    domain_module: str = Field("", description="Domain module involved in this step")
    sub_module: str = Field("", description="Sub-module involved in this step")
    operation: str = Field("", description="Operation performed in this step")
    code_entry_point: str = Field(
        "", description="Code entry point (function/method) for this step"
    )


class BusinessFlow(BaseModel):
    """A business flow identified in the project."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Name of the business flow")
    description: str = Field("", description="Description of the business flow")
    steps: list[BusinessFlowStep] = Field(
        default_factory=list, description="Ordered steps in the flow"
    )
    entry_point: str = Field(
        "", description="Entry point for this flow (e.g. API route, CLI command)"
    )
    importance: float = Field(
        0.0, ge=0.0, le=1.0, description="Importance score between 0 and 1"
    )
    involved_domains_count: int = Field(
        0, ge=0, description="Number of domain modules involved"
    )


class DomainModulesReport(BaseModel):
    """Report from the DomainModulesDetector agent."""

    model_config = ConfigDict(populate_by_name=True)

    domain_modules: list[DomainModule] = Field(
        default_factory=list, description="All identified domain modules"
    )
    domain_relations: list[DomainRelation] = Field(
        default_factory=list, description="Relationships between domain modules"
    )
    business_flows: list[BusinessFlow] = Field(
        default_factory=list, description="Identified business flows"
    )
    architecture_summary: str = Field(
        "", description="Summary of the domain architecture"
    )
    confidence_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Confidence in this analysis"
    )


# ---------------------------------------------------------------------------
# Key Module Report
# ---------------------------------------------------------------------------


class KeyModuleReport(BaseModel):
    """Report from the KeyModulesInsight agent for a specific domain."""

    model_config = ConfigDict(populate_by_name=True)

    domain_name: str = Field(..., description="Name of the domain being analyzed")
    domain_description: str = Field(
        "", description="Description of the domain"
    )
    key_files: list[str] = Field(
        default_factory=list, description="Key files in this domain"
    )
    key_interfaces: list[str] = Field(
        default_factory=list, description="Key interfaces, traits, or protocols"
    )
    entry_points: list[str] = Field(
        default_factory=list, description="Entry points into this domain"
    )
    patterns: list[str] = Field(
        default_factory=list, description="Design patterns identified"
    )
    complexity_notes: str = Field(
        "", description="Notes on complexity of this domain"
    )
    confidence_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Confidence in this analysis"
    )


# ---------------------------------------------------------------------------
# Database Overview Models
# ---------------------------------------------------------------------------


class DatabaseColumn(BaseModel):
    """A column in a database table."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Column name")
    data_type: str = Field("", description="SQL data type")
    is_nullable: bool = Field(True, description="Whether the column allows NULL")
    is_primary_key: bool = Field(False, description="Whether this is a primary key")
    is_foreign_key: bool = Field(False, description="Whether this is a foreign key")
    default_value: Optional[str] = Field(None, description="Default value if any")
    description: str = Field("", description="Description of the column's purpose")


class TableRelationship(BaseModel):
    """A relationship between two database tables."""

    model_config = ConfigDict(populate_by_name=True)

    from_table: str = Field(..., description="Source table name")
    to_table: str = Field(..., description="Target table name")
    relationship_type: str = Field(
        "one_to_many",
        description="Type of relationship (one_to_one, one_to_many, many_to_many)",
    )
    foreign_key: str = Field("", description="Foreign key column(s)")
    description: str = Field("", description="Description of the relationship")


class DatabaseTable(BaseModel):
    """A table in the database."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Table name")
    description: str = Field("", description="Description of the table's purpose")
    columns: list[DatabaseColumn] = Field(
        default_factory=list, description="Columns in this table"
    )
    row_count_estimate: Optional[int] = Field(
        None, description="Estimated number of rows"
    )
    indexes: list[str] = Field(
        default_factory=list, description="Index names or definitions"
    )


class DatabaseView(BaseModel):
    """A view in the database."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="View name")
    description: str = Field("", description="Description of the view's purpose")
    query_summary: str = Field("", description="Summary of the view's query logic")
    referenced_tables: list[str] = Field(
        default_factory=list, description="Tables referenced by this view"
    )


class StoredProcedure(BaseModel):
    """A stored procedure in the database."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Stored procedure name")
    description: str = Field("", description="Description of what it does")
    parameters: list[str] = Field(
        default_factory=list, description="Input parameters"
    )
    returns: str = Field("", description="What the procedure returns")


class DatabaseFunction(BaseModel):
    """A function in the database."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Function name")
    description: str = Field("", description="Description of what it does")
    parameters: list[str] = Field(
        default_factory=list, description="Input parameters"
    )
    return_type: str = Field("", description="Return type of the function")


class DataFlow(BaseModel):
    """Describes a data flow path through the database."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Name of this data flow")
    description: str = Field("", description="Description of the data flow")
    source_table: str = Field("", description="Source table")
    destination_table: str = Field("", description="Destination table")
    transformation: str = Field("", description="How data is transformed")


class DatabaseOverviewReport(BaseModel):
    """Report from the DatabaseOverviewAnalyzer agent."""

    model_config = ConfigDict(populate_by_name=True)

    project_name: str = Field("", description="Name of the project")
    database_type: str = Field(
        "", description="Type of database (PostgreSQL, MySQL, SQLite, etc.)"
    )
    description: str = Field("", description="High-level description of the database")
    tables: list[DatabaseTable] = Field(
        default_factory=list, description="All tables in the database"
    )
    views: list[DatabaseView] = Field(
        default_factory=list, description="All views in the database"
    )
    stored_procedures: list[StoredProcedure] = Field(
        default_factory=list, description="All stored procedures"
    )
    functions: list[DatabaseFunction] = Field(
        default_factory=list, description="All database functions"
    )
    table_relationships: list[TableRelationship] = Field(
        default_factory=list, description="Relationships between tables"
    )
    data_flows: list[DataFlow] = Field(
        default_factory=list, description="Data flow paths"
    )
    schema_summary: str = Field("", description="Summary of the overall schema design")
    confidence_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Confidence in this analysis"
    )


# ---------------------------------------------------------------------------
# Boundary Analysis Models
# ---------------------------------------------------------------------------


class CLIBoundary(BaseModel):
    """Boundary information for a CLI tool."""

    model_config = ConfigDict(populate_by_name=True)

    command: str = Field(..., description="CLI command name")
    description: str = Field("", description="Description of what the command does")
    subcommands: list[str] = Field(
        default_factory=list, description="Available subcommands"
    )
    flags: list[str] = Field(default_factory=list, description="Available flags/options")
    entry_point: str = Field("", description="Code entry point for this command")


class APIBoundary(BaseModel):
    """Boundary information for an API endpoint."""

    model_config = ConfigDict(populate_by_name=True)

    method: str = Field("GET", description="HTTP method (GET, POST, PUT, DELETE, etc.)")
    path: str = Field(..., description="API route path")
    description: str = Field("", description="Description of what this endpoint does")
    request_body: Optional[str] = Field(None, description="Request body schema description")
    response_body: Optional[str] = Field(None, description="Response body schema description")
    authentication: str = Field(
        "", description="Authentication requirements (none, token, OAuth, etc.)"
    )
    entry_point: str = Field("", description="Code entry point for this endpoint")


class RouterBoundary(BaseModel):
    """Boundary information for a router/module boundary."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Router or module name")
    description: str = Field("", description="Description of what this router handles")
    routes: list[str] = Field(
        default_factory=list, description="Routes or paths handled by this router"
    )
    middleware: list[str] = Field(
        default_factory=list, description="Middleware applied to this router"
    )
    entry_point: str = Field("", description="Code entry point")


class IntegrationSuggestion(BaseModel):
    """A suggestion for integration with external systems."""

    model_config = ConfigDict(populate_by_name=True)

    target_system: str = Field(
        ..., description="Name of the target system to integrate with"
    )
    suggestion: str = Field("", description="Description of the integration suggestion")
    effort_estimate: str = Field(
        "", description="Estimated effort (low, medium, high)"
    )
    benefit: str = Field("", description="Expected benefit of this integration")


class BoundaryAnalysisReport(BaseModel):
    """Report from the BoundaryAnalyzer agent."""

    model_config = ConfigDict(populate_by_name=True)

    cli_boundaries: list[CLIBoundary] = Field(
        default_factory=list, description="CLI tool boundaries"
    )
    api_boundaries: list[APIBoundary] = Field(
        default_factory=list, description="API endpoint boundaries"
    )
    router_boundaries: list[RouterBoundary] = Field(
        default_factory=list, description="Router/module boundaries"
    )
    integration_suggestions: list[IntegrationSuggestion] = Field(
        default_factory=list, description="Integration suggestions"
    )
    overall_boundary_description: str = Field(
        "", description="Overall description of system boundaries"
    )
    confidence_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Confidence in this analysis"
    )
