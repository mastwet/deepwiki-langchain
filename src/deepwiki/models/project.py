"""Pydantic data models for project structure analysis."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DirectoryPurpose(str, Enum):
    """Purpose classification for directories in a project."""

    Core = "Core"
    Config = "Config"
    Api = "Api"
    Database = "Database"
    Frontend = "Frontend"
    Test = "Test"
    Tool = "Tool"
    Docs = "Docs"
    Build = "Build"
    Other = "Other"


class FileInfo(BaseModel):
    """Information about a single file in the project."""

    model_config = ConfigDict(populate_by_name=True)

    path: str = Field(..., description="Relative path of the file from project root")
    name: str = Field(..., description="File name including extension")
    size: int = Field(0, description="File size in bytes")
    extension: str = Field("", description="File extension without the dot")
    is_core: bool = Field(False, description="Whether this file is a core/important file")
    importance_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Importance score between 0 and 1"
    )
    complexity_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Complexity score between 0 and 1"
    )
    last_modified: Optional[datetime] = Field(
        None, description="Last modification timestamp"
    )


class DirectoryDossier(BaseModel):
    """Dossier of information about a directory in the project."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., description="Directory name")
    path: str = Field(..., description="Relative path from project root")
    purpose: DirectoryPurpose = Field(
        DirectoryPurpose.Other, description="Classified purpose of this directory"
    )
    file_count: int = Field(0, ge=0, description="Number of files in this directory")
    subdirectory_count: int = Field(
        0, ge=0, description="Number of immediate subdirectories"
    )
    importance_score: float = Field(
        0.0, ge=0.0, le=1.0, description="Importance score between 0 and 1"
    )
    description: str = Field("", description="Brief description of the directory's purpose")
    files: list[FileInfo] = Field(
        default_factory=list, description="Files contained in this directory"
    )


class ProjectStructure(BaseModel):
    """Complete structural analysis of a project."""

    model_config = ConfigDict(populate_by_name=True)

    project_name: str = Field(..., description="Name of the project")
    root_path: str = Field(..., description="Absolute path to the project root")
    files: list[FileInfo] = Field(
        default_factory=list, description="All discovered files"
    )
    directories: list[DirectoryDossier] = Field(
        default_factory=list, description="All discovered directories"
    )
    total_files: int = Field(0, ge=0, description="Total number of files")
    total_directories: int = Field(0, ge=0, description="Total number of directories")
    file_types: dict[str, int] = Field(
        default_factory=dict,
        description="Mapping of file extension to count, e.g. {'py': 42, 'rs': 10}",
    )
    size_distribution: dict[str, int] = Field(
        default_factory=dict,
        description="Size distribution buckets, e.g. {'small': 100, 'medium': 50, 'large': 10}",
    )
