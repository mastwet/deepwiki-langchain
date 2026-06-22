"""Pydantic data models for code relationship analysis."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class DependencyType(str, Enum):
    """Type of dependency relationship between code components."""

    Import = "Import"
    FunctionCall = "FunctionCall"
    Inheritance = "Inheritance"
    Composition = "Composition"
    DataFlow = "DataFlow"
    Module = "Module"


class CoreDependency(BaseModel):
    """Represents a core dependency relationship between two components.

    Uses alias 'from' for the source field to match JSON serialization,
    while using 'from_field' as the Python attribute name (since 'from' is a
    reserved keyword in Python).
    """

    model_config = ConfigDict(populate_by_name=True)

    from_field: str = Field(
        ..., alias="from", description="Source component of the dependency"
    )
    to: str = Field(..., description="Target component of the dependency")
    dependency_type: DependencyType = Field(
        ..., description="Type of the dependency relationship"
    )
    description: str = Field(
        "", description="Human-readable description of the dependency"
    )


class RelationshipAnalysis(BaseModel):
    """Analysis of all core dependencies found in the project."""

    model_config = ConfigDict(populate_by_name=True)

    core_dependencies: list[CoreDependency] = Field(
        default_factory=list, description="All identified core dependencies"
    )
