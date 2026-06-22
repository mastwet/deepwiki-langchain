"""Language processor manager. Routes files to the correct parser by extension."""

from pathlib import Path

from .base import Dependency, InterfaceInfo, LanguageProcessor


class ParserManager:
    """Manages language processors and routes files to the correct parser."""

    def __init__(self) -> None:
        self._processors: list[LanguageProcessor] = []
        self._register_builtins()

    def _register_builtins(self) -> None:
        """Register all built-in language processors."""
        processors = []

        # Try to load tree-sitter based processors
        try:
            from .rust import RustProcessor
            processors.append(RustProcessor())
        except ImportError:
            pass

        try:
            from .python import PythonProcessor
            processors.append(PythonProcessor())
        except ImportError:
            pass

        try:
            from .javascript import JavaScriptProcessor
            processors.append(JavaScriptProcessor())
        except ImportError:
            pass

        try:
            from .typescript import TypeScriptProcessor
            processors.append(TypeScriptProcessor())
        except ImportError:
            pass

        try:
            from .java import JavaProcessor
            processors.append(JavaProcessor())
        except ImportError:
            pass

        # Always have generic fallback
        from .generic import GenericProcessor
        processors.append(GenericProcessor())

        self._processors = processors

    def get_parser(self, file_path: Path) -> LanguageProcessor | None:
        """Get the appropriate parser for a file based on extension."""
        ext = file_path.suffix.lstrip(".")
        if not ext:
            return None
        for proc in self._processors:
            if ext in proc.supported_extensions():
                return proc
        # Fall back to generic for any file
        return self._processors[-1] if self._processors else None

    def extract_dependencies(self, file_path: Path, content: str) -> list[Dependency]:
        """Extract dependencies from a file."""
        parser = self.get_parser(file_path)
        if parser is None:
            return []
        return parser.extract_dependencies(content, file_path)

    def extract_interfaces(self, file_path: Path, content: str) -> list[InterfaceInfo]:
        """Extract interface definitions from a file."""
        parser = self.get_parser(file_path)
        if parser is None:
            return []
        return parser.extract_interfaces(content, file_path)

    def calculate_complexity(self, content: str) -> dict:
        """Estimate code complexity metrics."""
        lines = content.splitlines()
        lines_of_code = len(lines)

        # Count function-like definitions
        fn_keywords = ("fn ", "def ", "function ", "async ", "func ", "pub fn ")
        number_of_functions = sum(
            1 for line in lines
            if any(line.strip().startswith(kw) for kw in fn_keywords)
        )

        # Simple cyclomatic complexity estimate (count branching keywords)
        branch_keywords = (
            "if ", "else if ", "elif ", "match ", "switch ",
            "for ", "while ", "catch ", "except ",
            "&&", "||", "?", "and ", "or ",
        )
        branch_count = sum(
            line.count(kw) for line in lines for kw in branch_keywords
        )
        cyclomatic = 1 + branch_count

        return {
            "lines_of_code": lines_of_code,
            "number_of_functions": number_of_functions,
            "cyclomatic_complexity": cyclomatic,
        }
