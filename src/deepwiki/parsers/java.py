"""Java language processor using tree-sitter.

Parses: import, package, class, interface, enum, method definitions.
"""

from pathlib import Path

from .base import Dependency, InterfaceInfo, LanguageProcessor

try:
    import tree_sitter_java as ts_java
    from tree_sitter import Language, Parser

    _LANG = Language(ts_java.language())
    _AVAILABLE = True
except ImportError:
    _AVAILABLE = False


class JavaProcessor(LanguageProcessor):
    """Tree-sitter based Java code parser."""

    def __init__(self) -> None:
        if not _AVAILABLE:
            raise ImportError("tree-sitter-java not installed")
        self.parser = Parser(_LANG)

    def supported_extensions(self) -> list[str]:
        return ["java"]

    def extract_dependencies(self, content: str, file_path: Path) -> list[Dependency]:
        tree = self.parser.parse(content.encode())
        deps: list[Dependency] = []

        for node in tree.root_node.children:
            # import X.Y.Z;
            if node.type == "import_declaration":
                # Find the scoped_identifier child
                for child in node.children:
                    if child.type in ("scoped_identifier", "identifier"):
                        module = child.text.decode()
                        deps.append(Dependency(
                            name=module.split(".")[0],
                            path=str(file_path),
                            is_external=True,
                            line_number=node.start_point[0] + 1,
                            dependency_type="import",
                        ))
                        break

        return deps

    def extract_interfaces(self, content: str, file_path: Path) -> list[InterfaceInfo]:
        tree = self.parser.parse(content.encode())
        interfaces: list[InterfaceInfo] = []

        self._walk_tree(tree.root_node, interfaces, content)
        return interfaces

    def _walk_tree(self, node, interfaces: list[InterfaceInfo], content: str) -> None:
        for child in node.children:
            if child.type == "class_declaration":
                name = child.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="class",
                        signature=f"class {name.text.decode()}",
                        line_number=child.start_point[0] + 1,
                    ))

            elif child.type == "interface_declaration":
                name = child.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="interface",
                        signature=f"interface {name.text.decode()}",
                        line_number=child.start_point[0] + 1,
                    ))

            elif child.type == "enum_declaration":
                name = child.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="enum",
                        signature=f"enum {name.text.decode()}",
                        line_number=child.start_point[0] + 1,
                    ))

            elif child.type == "method_declaration":
                name = child.child_by_field_name("name")
                if name:
                    sig = self._extract_method_sig(child)
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="method",
                        signature=sig,
                        line_number=child.start_point[0] + 1,
                    ))

            elif child.type == "constructor_declaration":
                name = child.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="constructor",
                        signature=f"{name.text.decode()}()",
                        line_number=child.start_point[0] + 1,
                    ))

            # Recurse into class/interface bodies
            if child.type in ("class_body", "interface_body", "enum_body",
                              "class_declaration", "interface_declaration"):
                self._walk_tree(child, interfaces, content)

    def _extract_method_sig(self, node) -> str:
        """Extract method signature (modifiers + type + name + params)."""
        text = node.text.decode()
        # Find the opening brace
        brace_pos = text.find("{")
        if brace_pos > 0:
            return text[:brace_pos].strip()[:200]
        return text.split("\n")[0].strip()[:200]
