from __future__ import annotations

import ast
from pathlib import Path

from repo_graph_kit.builders.python_ast import PythonAstGraphBuilder
from repo_graph_kit.graph import RepoGraph


DEFAULT_EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    "node_modules",
    "dist",
    "build",
}


def build_python_repo_graph(path: str | Path, exclude_dirs: set[str] | None = None) -> RepoGraph:
    root = Path(path).resolve()
    exclude_dirs = exclude_dirs or DEFAULT_EXCLUDE_DIRS

    graph = RepoGraph()

    for file_path in sorted(root.rglob("*.py")):
        if any(part in exclude_dirs for part in file_path.parts):
            continue

        module_name = _module_name(root, file_path)

        try:
            source = file_path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(file_path))
        except SyntaxError:
            continue
        except UnicodeDecodeError:
            continue

        PythonAstGraphBuilder(graph, file_path, module_name).build(tree)

    return graph


def _module_name(root: Path, file_path: Path) -> str:
    relative = file_path.relative_to(root).with_suffix("")
    parts = list(relative.parts)

    if parts[-1] == "__init__":
        parts = parts[:-1]

    return ".".join(parts) if parts else root.name
