"""KnowledgeSyncer — discovers and categorizes local documentation files."""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Categories for organizing knowledge documents
KNOWLEDGE_CATEGORIES = {
    "architecture": ["architecture", "adr", "design", "rfc"],
    "api": ["api", "openapi", "swagger", "endpoint"],
    "database": ["database", "schema", "migration", "sql"],
    "workflow": ["workflow", "process", "pipeline", "ci", "cd"],
    "deployment": ["deploy", "infrastructure", "kubernetes", "docker", "terraform"],
    "general": ["readme", "contributing", "changelog", "license"],
}

_DOC_EXTENSIONS = {".md", ".rst", ".txt", ".adoc", ".pdf"}


class KnowledgeSyncer:
    """Discovers and categorizes local documentation files.

    Scans a directory for documentation files and categorizes them
    by topic based on filename patterns.
    """

    def __init__(self, docs_path: Path, cache_dir: Path | None = None) -> None:
        """Initialize the KnowledgeSyncer.

        Args:
            docs_path: Path to the documentation directory.
            cache_dir: Optional cache directory for processed knowledge.
        """
        self.docs_path = docs_path
        self.cache_dir = cache_dir
        self._categories: dict[str, list[Path]] = {}

    def discover(self) -> dict[str, list[Path]]:
        """Discover and categorize all documentation files.

        Returns:
            Dict mapping category name to list of file paths.
        """
        if not self.docs_path.exists():
            logger.warning("Knowledge path does not exist: %s", self.docs_path)
            return {}

        categories: dict[str, list[Path]] = {cat: [] for cat in KNOWLEDGE_CATEGORIES}
        uncategorized: list[Path] = []

        for file_path in self.docs_path.rglob("*"):
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() not in _DOC_EXTENSIONS:
                continue

            # Skip hidden files
            if any(part.startswith(".") for part in file_path.parts):
                continue

            category = self._categorize(file_path)
            if category:
                categories[category].append(file_path)
            else:
                uncategorized.append(file_path)

        # Add uncategorized as "general" if any exist
        if uncategorized:
            categories["general"].extend(uncategorized)

        # Remove empty categories
        self._categories = {k: v for k, v in categories.items() if v}

        total = sum(len(files) for files in self._categories.values())
        logger.info("Discovered %d knowledge files in %d categories",
                     total, len(self._categories))

        return self._categories

    def _categorize(self, file_path: Path) -> str | None:
        """Categorize a file based on its path and name.

        Args:
            file_path: Path to categorize.

        Returns:
            Category name or None if no match.
        """
        path_lower = str(file_path).lower()
        name_lower = file_path.stem.lower()

        for category, keywords in KNOWLEDGE_CATEGORIES.items():
            for keyword in keywords:
                if keyword in path_lower or keyword in name_lower:
                    return category

        return None

    def get_files_for_category(self, category: str) -> list[Path]:
        """Get files for a specific category.

        Args:
            category: Category name.

        Returns:
            List of file paths in the category.
        """
        return self._categories.get(category, [])

    def read_file_content(self, file_path: Path, max_chars: int = 50000) -> str:
        """Read file content with size limit.

        Args:
            file_path: Path to read.
            max_chars: Maximum characters to read.

        Returns:
            File content string, or empty string on error.
        """
        if not file_path.exists():
            return ""

        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            if len(content) > max_chars:
                content = content[:max_chars]
            return content
        except OSError as e:
            logger.warning("Failed to read %s: %s", file_path, e)
            return ""
