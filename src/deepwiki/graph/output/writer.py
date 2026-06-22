"""DocTree writer — maps documentation to files and writes to disk."""

from __future__ import annotations

import logging
from pathlib import Path

from deepwiki.i18n import get_lang

logger = logging.getLogger(__name__)


def write_docs(
    output_path: Path,
    language: str,
    doc_overview: str,
    doc_architecture: str,
    doc_workflow: str,
    doc_key_modules: dict[str, str],
    doc_boundary: str,
    doc_database: str,
) -> list[Path]:
    """Write all documentation files to disk.

    Args:
        output_path: Root output directory.
        language: Language code for filename mapping.
        doc_overview: Overview documentation.
        doc_architecture: Architecture documentation.
        doc_workflow: Workflow documentation.
        doc_key_modules: Dict of domain_name -> documentation.
        doc_boundary: Boundary documentation.
        doc_database: Database documentation.

    Returns:
        List of paths to all written files.
    """
    lang = get_lang(language)
    filenames = lang["doc_filenames"]
    deep_exploration_dir = lang["deep_exploration_dir"]

    output_path.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    # Main documentation files
    docs = {
        filenames["overview"]: doc_overview,
        filenames["architecture"]: doc_architecture,
        filenames["workflow"]: doc_workflow,
        filenames["boundary"]: doc_boundary,
        filenames["database"]: doc_database,
    }

    for name, content in docs.items():
        if content:
            file_path = output_path / f"{name}.md"
            file_path.write_text(content, encoding="utf-8")
            written.append(file_path)
            logger.info("Wrote: %s (%d chars)", file_path, len(content))

    # Key modules — each domain gets its own file in a subdirectory
    if doc_key_modules:
        exploration_dir = output_path / deep_exploration_dir
        exploration_dir.mkdir(parents=True, exist_ok=True)

        for domain_name, content in doc_key_modules.items():
            # Sanitize filename
            safe_name = domain_name.replace("/", "_").replace("\\", "_").replace(" ", "_")
            file_path = exploration_dir / f"{safe_name}.md"
            file_path.write_text(content, encoding="utf-8")
            written.append(file_path)
            logger.info("Wrote: %s (%d chars)", file_path, len(content))

    return written
