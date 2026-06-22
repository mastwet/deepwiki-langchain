"""Pydantic data models for code analysis and insights."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from .project import DirectoryPurpose


class CodePurpose(str, Enum):
    """Purpose classification for source code files."""

    Controller = "Controller"
    Service = "Service"
    Repository = "Repository"
    Model = "Model"
    View = "View"
    Router = "Router"
    Config = "Config"
    Util = "Util"
    Database = "Database"
    Test = "Test"
    Tool = "Tool"
    Other = "Other"


class Dependency(BaseModel):
    """Represents a dependency of a code file."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Name of the dependency")
    path: str = Field("", description="Path or module specifier of the dependency")
    is_external: bool = Field(
        False, description="Whether this is an external (third-party) dependency"
    )
    line_number: Optional[int] = Field(
        None, description="Line number where the dependency is declared"
    )
    dependency_type: str = Field(
        "import", description="Type of dependency (import, require, use, etc.)"
    )
    version: Optional[str] = Field(
        None, description="Version constraint if specified"
    )


class InterfaceInfo(BaseModel):
    """Information about an interface, trait, or protocol defined in code."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Name of the interface")
    kind: str = Field(
        "interface",
        description="Kind of interface (interface, trait, protocol, abstract class)",
    )
    signature: str = Field("", description="Full signature or declaration")
    line_number: Optional[int] = Field(
        None, description="Line number where defined"
    )


class ParameterInfo(BaseModel):
    """Information about a function or method parameter."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Parameter name")
    type_hint: str = Field("", description="Type annotation or hint")
    description: str = Field("", description="Description of the parameter's purpose")


class CodeDossier(BaseModel):
    """Dossier of information extracted from a code file."""

    model_config = ConfigDict(populate_by_name=True)

    file_path: str = Field(..., description="Relative path of the source file")
    code_purpose: CodePurpose = Field(
        CodePurpose.Other, description="Classified purpose of this code file"
    )
    importance_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Importance score between 0 and 1"
    )
    source_summary: str = Field(
        "", description="Brief summary of the source code contents"
    )


class CodeInsight(BaseModel):
    """Detailed insight about a code file, combining dossier with analysis."""

    model_config = ConfigDict(populate_by_name=True)

    code_dossier: CodeDossier = Field(
        ..., description="The base code dossier for this file"
    )
    detailed_description: str = Field(
        "", description="Detailed description of the code's functionality and role"
    )


class FileInsight(BaseModel):
    """Complete insight about a file including all analysis results."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="File name")
    file_path: str = Field(..., description="Relative path of the file")
    code_purpose: CodePurpose = Field(
        CodePurpose.Other, description="Classified purpose of this code file"
    )
    importance_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Importance score between 0 and 1"
    )
    summary: str = Field("", description="Brief summary of the file")
    detailed_description: str = Field(
        "", description="Detailed description of the file's functionality"
    )
    source_summary: str = Field(
        "", description="Summary derived from source code analysis"
    )


class DirectoryInsight(BaseModel):
    """Insights about a directory and its contained files."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Directory name")
    path: str = Field(..., description="Relative path from project root")
    purpose: DirectoryPurpose = Field(
        DirectoryPurpose.Other, description="Classified purpose of this directory"
    )
    file_insights: list[FileInsight] = Field(
        default_factory=list, description="Insights for files in this directory"
    )


class CodeAndDirectoryInsights(BaseModel):
    """Container for all code and directory insights in a project."""

    model_config = ConfigDict(populate_by_name=True)

    directory_insights: list[DirectoryInsight] = Field(
        default_factory=list, description="Insights for all analyzed directories"
    )
