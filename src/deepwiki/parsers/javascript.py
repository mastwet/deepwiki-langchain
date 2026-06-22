"""JavaScript language processor using tree-sitter.

Parses: import, require, export function, class definitions.
"""

from pathlib import Path

from .base import Dependency, InterfaceInfo, LanguageProcessor

try:
    import tree_sitter_javascript as ts_js
    from tree_sitter import Language, Parser

    _LANG = Language(ts_js.language())
    _AVAILABLE = True
except ImportError:
    _AVAILABLE = False


class JavaScriptProcessor(LanguageProcessor):
    """Tree-sitter based JavaScript code parser."""

    def __init__(self) -> None:
        if not _AVAILABLE:
            raise ImportError("tree-sitter-javascript not installed")
        self.parser = Parser(_LANG)

    def supported_extensions(self) -> list[str]:
        return ["js", "jsx", "mjs", "cjs"]

    def extract_dependencies(self, content: str, file_path: Path) -> list[Dependency]:
        tree = self.parser.parse(content.encode())
        deps: list[Dependency] = []

        for node in tree.root_node.children:
            # import X from 'Y'
            if node.type == "import_statement":
                source = self._find_child(node, "string")
                if source:
                    module = source.text.decode().strip("'\"")
                    deps.append(Dependency(
                        name=module.split("/")[0],
                        path=str(file_path),
                        is_external=not module.startswith("."),
                        line_number=node.start_point[0] + 1,
                        dependency_type="import",
                    ))

            # const X = require('Y')
            elif node.type == "variable_declaration":
                for child in node.children:
                    if child.type == "call_expression":
                        fn = child.child_by_field_name("function")
                        if fn and fn.text.decode() == "require":
                            args = child.child_by_field_name("arguments")
                            if args:
                                for arg in args.children:
                                    if arg.type == "string":
                                        module = arg.text.decode().strip("'\"")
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

            # export function / export class
            elif node.type == "export_statement":
                for child in node.children:
                    if child.type in ("function_declaration", "class_declaration"):
                        name = child.child_by_field_name("name")
                        if name:
                            kind = "function" if "function" in child.type else "class"
                            interfaces.append(InterfaceInfo(
                                name=name.text.decode(),
                                kind=kind,
                                signature=self._get_line(content, child),
                                line_number=child.start_point[0] + 1,
                            ))

        return interfaces

    def _find_child(self, node, child_type: str):
        for c in node.children:
            if c.type == child_type:
                return c
        return None

    def _get_line(self, content: str, node) -> str:
        line_start = content.rfind("\n", 0, node.start_byte) + 1
        line_end = content.find("\n", node.end_byte)
        if line_end == -1:
            line_end = len(content)
        return content[line_start:line_end].strip()[:200]
