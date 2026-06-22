"""Python language processor using tree-sitter.

Parses: import, from...import, class, def, async def definitions.
"""

from pathlib import Path

from .base import Dependency, InterfaceInfo, LanguageProcessor

try:
    import tree_sitter_python as ts_python
    from tree_sitter import Language, Parser

    _LANG = Language(ts_python.language())
    _AVAILABLE = True
except ImportError:
    _AVAILABLE = False


class PythonProcessor(LanguageProcessor):
    """Tree-sitter based Python code parser."""

    def __init__(self) -> None:
        if not _AVAILABLE:
            raise ImportError("tree-sitter-python not installed")
        self.parser = Parser(_LANG)

    def supported_extensions(self) -> list[str]:
        return ["py"]

    def extract_dependencies(self, content: str, file_path: Path) -> list[Dependency]:
        tree = self.parser.parse(content.encode())
        deps: list[Dependency] = []

        for node in tree.root_node.children:
            # import X
            if node.type == "import_statement":
                for name_node in self._find_children(node, "dotted_name"):
                    module = name_node.text.decode()
                    deps.append(Dependency(
                        name=module.split(".")[0],
                        path=str(file_path),
                        is_external=True,
                        line_number=node.start_point[0] + 1,
                        dependency_type="import",
                    ))

            # from X import Y
            elif node.type == "import_from_statement":
                module_node = node.child_by_field_name("module_name")
                if module_node:
                    module = module_node.text.decode()
                    is_external = not module.startswith(".")
                    deps.append(Dependency(
                        name=module.split(".")[0],
                        path=str(file_path),
                        is_external=is_external,
                        line_number=node.start_point[0] + 1,
                        dependency_type="from",
                    ))

        return deps

    def extract_interfaces(self, content: str, file_path: Path) -> list[InterfaceInfo]:
        tree = self.parser.parse(content.encode())
        interfaces: list[InterfaceInfo] = []

        self._walk_tree(tree.root_node, interfaces)
        return interfaces

    def _walk_tree(self, node, interfaces: list[InterfaceInfo]) -> None:
        """Recursively walk the AST to find class and function definitions."""
        for child in node.children:
            if child.type == "class_definition":
                name = child.child_by_field_name("name")
                if name:
                    # Extract bases
                    bases_node = child.child_by_field_name("superclasses")
                    bases = f"({bases_node.text.decode()})" if bases_node else ""
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="class",
                        signature=f"class {name.text.decode()}{bases}",
                        line_number=child.start_point[0] + 1,
                    ))

            elif child.type in ("function_definition", "async_definition"):
                name = child.child_by_field_name("name")
                params = child.child_by_field_name("parameters")
                ret = child.child_by_field_name("return_type")
                if name:
                    sig_parts = []
                    if child.type == "async_definition":
                        sig_parts.append("async")
                    sig_parts.append("def")
                    sig_parts.append(name.text.decode())
                    if params:
                        sig_parts.append(params.text.decode())
                    if ret:
                        sig_parts.append(f"-> {ret.text.decode()}")
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="function",
                        signature=" ".join(sig_parts),
                        line_number=child.start_point[0] + 1,
                    ))

            # Recurse into nested scopes
            if child.type in ("class_definition", "block", "module"):
                self._walk_tree(child, interfaces)

    def _find_children(self, node, child_type: str) -> list:
        """Find all direct children of a given type."""
        return [c for c in node.children if c.type == child_type]
