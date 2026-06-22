"""Formatting utilities for project data to LLM-consumable strings."""

from __future__ import annotations

from pathlib import Path

from deepwiki.models.code import CodeAndDirectoryInsights


def format_structure(project_name: str, root_path: str, files: list[dict]) -> str:
    """Render project file list as a tree text representation.

    Uses box-drawing characters (├── └── │) for visual tree structure.

    Args:
        project_name: Name of the project root directory.
        root_path: Absolute path to the project root.
        files: List of file dicts with at least a 'path' key (relative).

    Returns:
        Multiline string with tree-formatted file listing.
    """
    if not files:
        return f"{project_name}/\n(empty)"

    # Build a set of all paths for tree construction
    rel_paths = sorted(f["path"] for f in files)
    all_dirs: set[str] = set()
    for p in rel_paths:
        parts = Path(p).parts
        for i in range(1, len(parts)):
            all_dirs.add(str(Path(*parts[:i])))

    # Merge dirs and files into a sorted entry list
    entries: list[tuple[str, bool]] = []  # (path, is_dir)
    for d in sorted(all_dirs):
        entries.append((d, True))
    for p in rel_paths:
        entries.append((p, False))

    # Build tree lines
    lines: list[str] = [f"{project_name}/"]

    def _depth(path: str) -> int:
        return len(Path(path).parts)

    def _name(path: str) -> str:
        return Path(path).name

    # Group entries by parent for proper tree rendering
    rendered: set[str] = set()

    def _render_children(parent: str, prefix: str) -> None:
        children = [
            (p, is_dir)
            for p, is_dir in entries
            if str(Path(p).parent) == parent and p not in rendered
        ]
        # Also check for root-level files when parent is empty
        if not parent:
            children = [
                (p, is_dir)
                for p, is_dir in entries
                if (str(Path(p).parent) == "." or str(Path(p).parent) == "") and p not in rendered
            ]
        children.sort(key=lambda x: (not x[1], x[0]))  # dirs first, then files

        for i, (child_path, is_dir) in enumerate(children):
            rendered.add(child_path)
            is_last = i == len(children) - 1
            connector = "└── " if is_last else "├── "
            suffix = "/" if is_dir else ""
            lines.append(f"{prefix}{connector}{_name(child_path)}{suffix}")

            if is_dir:
                extension = "    " if is_last else "│   "
                _render_children(child_path, prefix + extension)

    _render_children("", "")
    return "\n".join(lines)


def format_insights(code_insights: CodeAndDirectoryInsights) -> str:
    """Format CodeAndDirectoryInsights for LLM consumption.

    Provides a compact summary: one header per directory, one line per file.

    Args:
        code_insights: The code and directory insights to format.

    Returns:
        Formatted string with directory and file summaries.
    """
    if not code_insights.directory_insights:
        return "(no code insights available)"

    sections: list[str] = []
    for di in code_insights.directory_insights:
        header = f"## {di.path or di.name}"
        if di.purpose.value != "Other":
            header += f" [{di.purpose.value}]"
        lines = [header]

        if di.file_insights:
            for fi in di.file_insights:
                score_str = f"{fi.importance_score:.1f}" if fi.importance_score else ""
                summary = fi.summary or fi.source_summary or ""
                line = f"  - {fi.name}"
                if score_str:
                    line += f" (score={score_str})"
                if summary:
                    line += f": {summary[:120]}"
                lines.append(line)
        else:
            lines.append("  (no files)")

        sections.append("\n".join(lines))

    return "\n\n".join(sections)
