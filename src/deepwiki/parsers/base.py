"""Language processor base class and shared types.

Replaces Rust's LanguageProcessor trait from language_processors/mod.rs.
Uses tree-sitter for AST-based analysis instead of regex.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Dependency:
    """A code dependency (import/use/require)."""

    name: str
    path: str
    is_external: bool
    line_number: int | None = None
    dependency_type: str = "import"  # "use" | "import" | "require" | "from"
    version: str | None = None


@dataclass
class InterfaceInfo:
    """A code interface definition (function/struct/class/trait)."""

    name: str
    kind: str  # "function" | "struct" | "class" | "trait" | "interface" | "enum"
    signature: str
    line_number: int = 0
    parameters: list[dict] = field(default_factory=list)


class LanguageProcessor(ABC):
    """Base class for language-specific code parsers.

    Each processor uses tree-sitter to extract structural information
    from source code files.
    """

    @abstractmethod
    def supported_extensions(self) -> list[str]:
        """Return list of file extensions this processor handles (without dot)."""
        ...

    @abstractmethod
    def extract_dependencies(self, content: str, file_path: Path) -> list[Dependency]:
        """Extract import/use/require statements from source code."""
        ...

    @abstractmethod
    def extract_interfaces(self, content: str, file_path: Path) -> list[InterfaceInfo]:
        """Extract function/struct/class/trait definitions from source code."""
        ...

    def language_name(self) -> str:
        """Human-readable language name."""
        return self.__class__.__name__.replace("Processor", "")
