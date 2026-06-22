"""Generic language processor using regex fallback.

Used for languages without a tree-sitter parser.
Covers: import, require, function, class patterns across common languages.
"""

import re
from pathlib import Path

from .base import Dependency, InterfaceInfo, LanguageProcessor


class GenericProcessor(LanguageProcessor):
    """Regex-based fallback processor for unsupported languages."""

    # Matches: import X, from X import Y, require('X'), use X
    _IMPORT_PATTERNS = [
        re.compile(r'^\s*(?:import|from)\s+([a-zA-Z_][\w.]*)', re.MULTILINE),
        re.compile(r'''(?:require|import)\s*\(\s*['"]([^'"]+)['"]\s*\)''', re.MULTILINE),
        re.compile(r'^\s*use\s+([a-zA-Z_][\w:]*);', re.MULTILINE),  # Rust/PHP
        re.compile(r'^\s*#include\s+[<"]([^>"]+)[>"]', re.MULTILINE),  # C/C++
    ]

    # Matches: function X, def X, class X, struct X, interface X, enum X
    _INTERFACE_PATTERNS = [
        (re.compile(r'^\s*(?:async\s+)?function\s+(\w+)', re.MULTILINE), "function"),
        (re.compile(r'^\s*(?:export\s+)?(?:async\s+)?function\s+(\w+)', re.MULTILINE), "function"),
        (re.compile(r'^\s*(?:public|private|protected)?\s*(?:static\s+)?(?:\w+\s+)?(\w+)\s*\([^)]*\)\s*\{', re.MULTILINE), "method"),
        (re.compile(r'^\s*class\s+(\w+)', re.MULTILINE), "class"),
        (re.compile(r'^\s*(?:pub\s+)?struct\s+(\w+)', re.MULTILINE), "struct"),
        (re.compile(r'^\s*(?:pub\s+)?interface\s+(\w+)', re.MULTILINE), "interface"),
        (re.compile(r'^\s*(?:pub\s+)?enum\s+(\w+)', re.MULTILINE), "enum"),
        (re.compile(r'^\s*(?:pub\s+)?trait\s+(\w+)', re.MULTILINE), "trait"),
        (re.compile(r'^\s*def\s+(\w+)', re.MULTILINE), "function"),
        (re.compile(r'^\s*func\s+(\w+)', re.MULTILINE), "function"),  # Go
    ]

    # Common external package prefixes (heuristic)
    _EXTERNAL_PREFIXES = {
        "js": ("react", "vue", "angular", "lodash", "axios", "express", "@"),
        "ts": ("react", "vue", "angular", "lodash", "axios", "express", "@"),
        "py": ("os", "sys", "json", "re", "typing", "collections", "pathlib", "asyncio"),
    }

    def supported_extensions(self) -> list[str]:
        # Generic processor is the fallback for everything
        return []

    def extract_dependencies(self, content: str, file_path: Path) -> list[Dependency]:
        deps: list[Dependency] = []
        ext = file_path.suffix.lstrip(".")

        for pattern in self._IMPORT_PATTERNS:
            for match in pattern.finditer(content):
                name = match.group(1)
                line_num = content[:match.start()].count("\n") + 1

                # Heuristic: determine if external
                is_external = True
                if name.startswith((".", "./", "../")):
                    is_external = False
                elif ext in self._EXTERNAL_PREFIXES:
                    if any(name.startswith(p) for p in self._EXTERNAL_PREFIXES[ext]):
                        is_external = True

                deps.append(Dependency(
                    name=name.split(".")[0].split("/")[0],
                    path=str(file_path),
                    is_external=is_external,
                    line_number=line_num,
                    dependency_type="import",
                ))

        return deps

    def extract_interfaces(self, content: str, file_path: Path) -> list[InterfaceInfo]:
        interfaces: list[InterfaceInfo] = []
        seen = set()

        for pattern, kind in self._INTERFACE_PATTERNS:
            for match in pattern.finditer(content):
                name = match.group(1)
                # Deduplicate (same name at same line)
                line_num = content[:match.start()].count("\n") + 1
                key = (name, line_num)
                if key in seen:
                    continue
                seen.add(key)

                # Get the full line as signature
                line_start = content.rfind("\n", 0, match.start()) + 1
                line_end = content.find("\n", match.end())
                if line_end == -1:
                    line_end = len(content)
                sig = content[line_start:line_end].strip()

                interfaces.append(InterfaceInfo(
                    name=name,
                    kind=kind,
                    signature=sig[:200],  # Truncate very long signatures
                    line_number=line_num,
                ))

        return interfaces
