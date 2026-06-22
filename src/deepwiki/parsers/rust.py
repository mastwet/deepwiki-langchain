"""Rust language processor using tree-sitter.

Parses: use, mod, fn, struct, trait, impl, enum definitions.
Replaces Rust's regex-based RustProcessor (344 lines) with ~100 lines of tree-sitter.
"""

from pathlib import Path

from .base import Dependency, InterfaceInfo, LanguageProcessor

try:
    import tree_sitter_rust as ts_rust
    from tree_sitter import Language, Parser

    _LANG = Language(ts_rust.language())
    _AVAILABLE = True
except ImportError:
    _AVAILABLE = False


class RustProcessor(LanguageProcessor):
    """Tree-sitter based Rust code parser."""

    def __init__(self) -> None:
        if not _AVAILABLE:
            raise ImportError("tree-sitter-rust not installed")
        self.parser = Parser(_LANG)

    def supported_extensions(self) -> list[str]:
        return ["rs"]

    def extract_dependencies(self, content: str, file_path: Path) -> list[Dependency]:
        tree = self.parser.parse(content.encode())
        deps: list[Dependency] = []

        for node in tree.root_node.children:
            # use statements
            if node.type == "use_declaration":
                use_path = self._extract_use_path(node)
                if use_path:
                    is_external = not use_path.startswith(("crate::", "super::", "self::"))
                    deps.append(Dependency(
                        name=use_path.split("::")[0],
                        path=str(file_path),
                        is_external=is_external,
                        line_number=node.start_point[0] + 1,
                        dependency_type="use",
                    ))

            # mod statements
            elif node.type == "mod_item":
                name_node = node.child_by_field_name("name")
                if name_node:
                    deps.append(Dependency(
                        name=name_node.text.decode(),
                        path=str(file_path),
                        is_external=False,
                        line_number=node.start_point[0] + 1,
                        dependency_type="mod",
                    ))

        return deps

    def extract_interfaces(self, content: str, file_path: Path) -> list[InterfaceInfo]:
        tree = self.parser.parse(content.encode())
        interfaces: list[InterfaceInfo] = []

        for node in tree.root_node.children:
            if node.type == "function_item":
                name = node.child_by_field_name("name")
                if name:
                    sig = self._extract_function_sig(node)
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="function",
                        signature=sig,
                        line_number=node.start_point[0] + 1,
                    ))

            elif node.type == "struct_item":
                name = node.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="struct",
                        signature=f"struct {name.text.decode()}",
                        line_number=node.start_point[0] + 1,
                    ))

            elif node.type == "trait_item":
                name = node.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="trait",
                        signature=f"trait {name.text.decode()}",
                        line_number=node.start_point[0] + 1,
                    ))

            elif node.type == "enum_item":
                name = node.child_by_field_name("name")
                if name:
                    interfaces.append(InterfaceInfo(
                        name=name.text.decode(),
                        kind="enum",
                        signature=f"enum {name.text.decode()}",
                        line_number=node.start_point[0] + 1,
                    ))

            elif node.type == "impl_item":
                type_node = node.child_by_field_name("type")
                if type_node:
                    trait_node = node.child_by_field_name("trait")
                    if trait_node:
                        sig = f"impl {trait_node.text.decode()} for {type_node.text.decode()}"
                    else:
                        sig = f"impl {type_node.text.decode()}"
                    interfaces.append(InterfaceInfo(
                        name=type_node.text.decode(),
                        kind="impl",
                        signature=sig,
                        line_number=node.start_point[0] + 1,
                    ))

        return interfaces

    def _extract_use_path(self, node) -> str | None:
        """Extract the full path from a use_declaration node."""
        for child in node.children:
            if child.type in ("scoped_identifier", "scoped_use_list", "identifier"):
                return child.text.decode()
        return None

    def _extract_function_sig(self, node) -> str:
        """Extract function signature (everything before the body)."""
        text = node.text.decode()
        # Find the opening brace of the body
        depth = 0
        for i, ch in enumerate(text):
            if ch == "{":
                if depth == 0:
                    return text[:i].strip()
                depth += 1
            elif ch == "}":
                depth -= 1
        return text.split("{")[0].strip()
