from __future__ import annotations

import ast
from pathlib import Path

from repo_graph_kit.graph import RepoGraph
from repo_graph_kit.models import GraphEdge, GraphNode


class PythonAstGraphBuilder(ast.NodeVisitor):
    def __init__(self, graph: RepoGraph, file_path: Path, module_name: str) -> None:
        self.graph = graph
        self.file_path = str(file_path)
        self.module_name = module_name
        self.current_scope = f"module:{module_name}"
        self.defined_symbols: dict[str, str] = {}
        self.import_aliases: dict[str, str] = {}

    def build(self, tree: ast.AST) -> None:
        module_id = f"module:{self.module_name}"
        self.graph.add_node(GraphNode(
            id=module_id,
            type="module",
            name=self.module_name,
            file=self.file_path,
        ))

        # First pass: collect top-level definitions for better local call resolution.
        for node in getattr(tree, "body", []):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.defined_symbols[node.name] = (
                    f"class:{self.module_name}.{node.name}"
                    if isinstance(node, ast.ClassDef)
                    else f"function:{self.module_name}.{node.name}"
                )

        self.visit(tree)

    def visit_Import(self, node: ast.Import) -> None:
        source = f"module:{self.module_name}"

        for alias in node.names:
            local_name = alias.asname or alias.name.split(".")[0]
            self.import_aliases[local_name] = alias.name
            target = f"external:{alias.name}"

            self.graph.add_node(GraphNode(
                id=target,
                type="external_package",
                name=alias.name,
            ))
            self.graph.add_edge(GraphEdge(
                source=source,
                target=target,
                type="imports",
                file=self.file_path,
                line=node.lineno,
                metadata={"alias": alias.asname},
            ))

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if not node.module:
            return

        source = f"module:{self.module_name}"
        target = f"module:{node.module}"

        self.graph.add_node(GraphNode(
            id=target,
            type="module",
            name=node.module,
        ))
        self.graph.add_edge(GraphEdge(
            source=source,
            target=target,
            type="imports",
            file=self.file_path,
            line=node.lineno,
            metadata={
                "names": [alias.name for alias in node.names],
                "level": node.level,
            },
        ))

        for alias in node.names:
            if alias.name == "*":
                continue
            local_name = alias.asname or alias.name
            self.import_aliases[local_name] = f"{node.module}.{alias.name}"

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        class_id = f"class:{self.module_name}.{node.name}"
        module_id = f"module:{self.module_name}"
        self.defined_symbols[node.name] = class_id

        self.graph.add_node(GraphNode(
            id=class_id,
            type="class",
            name=node.name,
            file=self.file_path,
            line=node.lineno,
        ))
        self.graph.add_edge(GraphEdge(
            source=module_id,
            target=class_id,
            type="defines",
            file=self.file_path,
            line=node.lineno,
        ))

        for base in node.bases:
            base_name = self._expr_name(base)
            if base_name:
                resolved = self._resolve_name(base_name)
                base_id = f"class_ref:{resolved}"
                self.graph.add_node(GraphNode(
                    id=base_id,
                    type="class_ref",
                    name=resolved,
                ))
                self.graph.add_edge(GraphEdge(
                    source=class_id,
                    target=base_id,
                    type="inherits",
                    file=self.file_path,
                    line=node.lineno,
                ))

        previous_scope = self.current_scope
        self.current_scope = class_id
        self.generic_visit(node)
        self.current_scope = previous_scope

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_function(node, is_async=False)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_function(node, is_async=True)

    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef, is_async: bool) -> None:
        if self.current_scope.startswith("class:"):
            owner = self.current_scope.removeprefix("class:")
            function_id = f"method:{owner}.{node.name}"
            node_type = "method"
        else:
            function_id = f"function:{self.module_name}.{node.name}"
            node_type = "function"
            self.defined_symbols[node.name] = function_id

        self.graph.add_node(GraphNode(
            id=function_id,
            type=node_type,
            name=node.name,
            file=self.file_path,
            line=node.lineno,
            metadata={
                "args": [arg.arg for arg in node.args.args],
                "async": is_async,
                "decorators": [self._expr_name(d) for d in node.decorator_list if self._expr_name(d)],
            },
        ))
        self.graph.add_edge(GraphEdge(
            source=self.current_scope,
            target=function_id,
            type="defines",
            file=self.file_path,
            line=node.lineno,
        ))

        previous_scope = self.current_scope
        self.current_scope = function_id
        self.generic_visit(node)
        self.current_scope = previous_scope

    def visit_Call(self, node: ast.Call) -> None:
        call_name = self._expr_name(node.func)
        if call_name:
            target_id, target_type, resolved_name = self._resolve_call_target(call_name)

            self.graph.add_node(GraphNode(
                id=target_id,
                type=target_type,
                name=resolved_name,
                file=self.file_path,
                line=node.lineno,
            ))
            self.graph.add_edge(GraphEdge(
                source=self.current_scope,
                target=target_id,
                type="calls",
                file=self.file_path,
                line=node.lineno,
                metadata={"raw_name": call_name},
            ))

        self.generic_visit(node)

    def _resolve_call_target(self, call_name: str) -> tuple[str, str, str]:
        if call_name in self.defined_symbols:
            return self.defined_symbols[call_name], "resolved_call", call_name

        root_name = call_name.split(".", 1)[0]
        if root_name in self.import_aliases:
            imported = self.import_aliases[root_name]
            suffix = call_name[len(root_name):]
            resolved = f"{imported}{suffix}"
            return f"call:{resolved}", "imported_call", resolved

        return f"call:{call_name}", "call", call_name

    def _resolve_name(self, name: str) -> str:
        root_name = name.split(".", 1)[0]
        if root_name in self.import_aliases:
            return f"{self.import_aliases[root_name]}{name[len(root_name):]}"
        return name

    def _expr_name(self, node: ast.AST) -> str | None:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            parent = self._expr_name(node.value)
            return f"{parent}.{node.attr}" if parent else node.attr
        if isinstance(node, ast.Call):
            return self._expr_name(node.func)
        return None
