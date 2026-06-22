"""TypeScript language processor using tree-sitter.

Extends JavaScript processor with TypeScript-specific syntax (interfaces, type aliases).
"""

from pathlib import Path

from .base import Dependency, InterfaceInfo, LanguageProcessor

try:
    import tree_sitter_typescript as ts_ts
    from tree_sitter import Language, Parser

    _LANG = Language(ts_ts.language_typescript())
    _AVAILABLE = True
except ImportError:
    _AVAILABLE = False


class TypeScriptProcessor(LanguageProcessor):
    """Tree-sitter based TypeScript code parser."""

    def __init__(self) -> None:
        if not _AVAILABLE:
            raise ImportError("tree-sitter-typescript not installed")
        self.parser = Parser(_LANG)

    def supported_extensions(self) -> list[str]:
        return ["ts", "tsx", "mts", "cts"]

    def extract_dependencies(self, content: str, file_path: Path) -> list[Dependency]:
        tree = self.parser.parse(content.encode())
        deps: list[Dependency] = []

        for node in tree.root_node.children:
            if node.type == "import_statement":
                source = self._find_string_child(node)
                if source:
                    module = source.text.decode().strip("'\"")
                    deps.append(Dependency(
                        name=module.split("/")[0],
                        path=str(file_path),
                        is_external=not module.startswith("."),
                        line_number=node.start_point[0] + 1,
                        dependency_type="import",
                    ))

            elif node.type == "import_require_clause":
                source = self._find_string_child(node)
                if source:
                    module = source.text.decode().strip("'\"")
                    deps.append(Dependency(
                        name=module.split("/")[0],
                        path=str(file_path),
                        is_external=not module.startswith("."),
                        line_number=node.start_point[0] + 1,
                        dependency_type="require",
                    ))

        return deps

    def extract_interfaces(self, content: str, file_path: Path) -> list[InterfaceInfo]:
        tree = self.parser.parse(content.encode())
        interfaces: list[InterfaceInfo] = []

        for node in tree.root_node.children:
            if node.type in ("function_declaration", "generator_function_declaration"):
                name = node.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="function",
                        signature=self._get_line(content, node),
                        line_number=node.start_point[0] + 1,
                    ))

            elif node.type == "class_declaration":
                name = node.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="class",
                        signature=f"class {name.text.decode()}",
                        line_number=node.start_point[0] + 1,
                    ))

            elif node.type == "interface_declaration":
                name = node.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="interface",
                        signature=f"interface {name.text.decode()}",
                        line_number=node.start_point[0] + 1,
                    ))

            elif node.type == "type_alias_declaration":
                name = node.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="type",
                        signature=f"type {name.text.decode()}",
                        line_number=node.start_point[0] + 1,
                    ))

            elif node.type == "enum_declaration":
                name = node.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="enum",
                        signature=f"enum {name.text.decode()}",
                        line_number=node.start_point[0] + 1,
                    ))

            # export declarations
            elif node.type == "export_statement":
                for child in node.children:
                    if child.type in ("function_declaration", "class_declaration",
                                      "interface_declaration", "type_alias_declaration"):
                        name = child.child_by_field_name("name")
                        if name:
                            kind = child.type.replace("_declaration", "").replace("_", " ")
                            interfaces.append(InterfaceInfo(
                                name=name.text.decode(),
                                kind=kind,
                                signature=self._get_line(content, child),
                                line_number=child.start_point[0] + 1,
                            ))

        return interfaces

    def _find_string_child(self, node):
        for c in node.children:
            if c.type == "string":
                return c
            # Recurse one level for nested structures
            for cc in c.children:
                if cc.type == "string":
                    return cc
        return None

    def _get_line(self, content: str, node) -> str:
        line_start = content.rfind("\n", 0, node.start_byte) + 1
        line_end = content.find("\n", node.end_byte)
        if line_end == -1:
            line_end = len(content)
        return content[line_start:line_end].strip()[:200]
