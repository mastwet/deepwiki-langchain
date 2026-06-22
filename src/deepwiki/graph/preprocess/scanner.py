"""Project structure scanning — filesystem walk and README extraction."""

from __future__ import annotations

import os
from pathlib import Path

from deepwiki.models.project import DirectoryDossier, FileInfo, ProjectStructure

_EXCLUDE_DIRS: set[str] = {
    ".git", ".svn", ".hg",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".tox", ".eggs",
    "node_modules", ".next", ".nuxt",
    ".venv", "venv", "env", ".env",
    "dist", "build", "target", "out",
    "coverage", ".coverage",
    ".idea", ".vscode",
}

_EXCLUDE_EXTENSIONS: set[str] = {
    "pyc", "pyo", "class", "o", "so", "dylib", "dll",
    "exe", "bin", "lock",
}

README_NAMES: tuple[str, ...] = ("README.md", "readme.md", "README.rst", "README.txt", "README")
MAX_README_SIZE = 50_000


def _is_excluded(name: str) -> bool:
    """Check if a directory name should be excluded."""
    return name in _EXCLUDE_DIRS


def _file_extension(name: str) -> str:
    """Extract extension without dot, or empty string."""
    _, ext = os.path.splitext(name)
    return ext.lstrip(".").lower()


def _importance_heuristic(name: str, ext: str, size: int) -> float:
    """Heuristic importance score based on file properties."""
    score = 0.3

    # Core entry files
    if name in ("main.py", "main.rs", "main.go", "index.ts", "index.js", "app.py", "lib.rs"):
        score += 0.3

    # Config files
    if name in ("Cargo.toml", "pyproject.toml", "package.json", "setup.py", "go.mod"):
        score += 0.2

    # Backend languages
    if ext in ("py", "rs", "go", "java", "kt"):
        score += 0.15

    # Size sweet spot (1KB - 50KB)
    if 1024 <= size <= 51200:
        score += 0.1

    # Small penalty for very small files
    if size < 100:
        score -= 0.1

    return max(0.0, min(1.0, score))


def _size_bucket(size: int) -> str:
    """Categorize file size into a bucket."""
    if size < 1024:
        return "small"
    elif size < 10240:
        return "medium"
    elif size < 102400:
        return "large"
    else:
        return "xlarge"


def scan_project_structure(project_path: Path) -> ProjectStructure:
    """Recursively scan a project directory and build a ProjectStructure.

    Excludes common non-source directories (node_modules, .git, __pycache__, etc.)
    and binary/compiled file extensions.

    Args:
        project_path: Absolute path to the project root.

    Returns:
        Populated ProjectStructure with directories, files, and metadata.
    """
    project_name = project_path.name
    all_files: list[FileInfo] = []
    dir_children: dict[str, list[FileInfo]] = {}  # rel_dir -> [FileInfo]
    file_types: dict[str, int] = {}
    size_dist: dict[str, int] = {"small": 0, "medium": 0, "large": 0, "xlarge": 0}

    for dirpath, dirnames, filenames in os.walk(project_path):
        # Prune excluded directories in-place
        dirnames[:] = [d for d in dirnames if not _is_excluded(d)]

        rel_dir = os.path.relpath(dirpath, project_path)
        if rel_dir == ".":
            rel_dir = ""

        for fname in filenames:
            ext = _file_extension(fname)
            if ext in _EXCLUDE_EXTENSIONS:
                continue

            full_path = os.path.join(dirpath, fname)
            try:
                size = os.path.getsize(full_path)
            except OSError:
                continue

            rel_path = os.path.relpath(full_path, project_path)
            importance = _importance_heuristic(fname, ext, size)

            fi = FileInfo(
                path=rel_path,
                name=fname,
                size=size,
                extension=ext,
                importance_score=importance,
            )
            all_files.append(fi)

            # Track by directory
            if rel_dir not in dir_children:
                dir_children[rel_dir] = []
            dir_children[rel_dir].append(fi)

            # Stats
            if ext:
                file_types[ext] = file_types.get(ext, 0) + 1
            bucket = _size_bucket(size)
            size_dist[bucket] = size_dist.get(bucket, 0) + 1

    # Build DirectoryDossier list
    directories: list[DirectoryDossier] = []
    for rel_dir in sorted(dir_children.keys()):
        children = dir_children[rel_dir]
        dir_name = Path(rel_dir).name if rel_dir else project_name

        # Count immediate subdirectories
        subdir_count = sum(
            1 for d in dir_children
            if d != rel_dir and d.startswith(rel_dir + os.sep)
            and os.sep not in d[len(rel_dir) + 1:]
        )

        directories.append(DirectoryDossier(
            name=dir_name,
            path=rel_dir,
            file_count=len(children),
            subdirectory_count=subdir_count,
            files=children,
        ))

    return ProjectStructure(
        project_name=project_name,
        root_path=str(project_path),
        files=all_files,
        directories=directories,
        total_files=len(all_files),
        total_directories=len(directories),
        file_types=file_types,
        size_distribution=size_dist,
    )


def extract_readme(project_path: Path) -> str:
    """Find and read the README file from a project.

    Searches for README files in order of preference: README.md, readme.md,
    README.rst, README.txt, README.

    Args:
        project_path: Absolute path to the project root.

    Returns:
        README content truncated to MAX_README_SIZE characters, or empty string.
    """
    for name in README_NAMES:
        readme_path = project_path / name
        if readme_path.is_file():
            try:
                content = readme_path.read_text(encoding="utf-8", errors="replace")
                if len(content) > MAX_README_SIZE:
                    content = content[:MAX_README_SIZE]
                return content
            except OSError:
                continue
    return ""
