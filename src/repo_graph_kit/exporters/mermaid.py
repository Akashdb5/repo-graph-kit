from __future__ import annotations

import re

from repo_graph_kit.graph import RepoGraph


def graph_to_mermaid(graph: RepoGraph, max_edges: int | None = 250) -> str:
    lines = ["graph TD"]

    for edge in graph.edges[:max_edges]:
        source = _safe_id(edge.source)
        target = _safe_id(edge.target)
        source_label = _label(edge.source)
        target_label = _label(edge.target)
        label = edge.type

        lines.append(f'  {source}["{source_label}"] -->|{label}| {target}["{target_label}"]')

    if max_edges is not None and len(graph.edges) > max_edges:
        lines.append(f'  omitted["... {len(graph.edges) - max_edges} more edges omitted ..."]')

    return "\n".join(lines)


def _safe_id(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]", "_", value)


def _label(value: str) -> str:
    return value.replace('"', "'")
