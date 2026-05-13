from __future__ import annotations

from repo_graph_kit.graph import RepoGraph
from repo_graph_kit.models import GraphNode


DEFAULT_IGNORED_NAMES = {
    "__init__",
    "__repr__",
    "__str__",
    "__enter__",
    "__exit__",
    "main",
}


def find_dead_code_candidates(graph: RepoGraph) -> list[GraphNode]:
    candidates: list[GraphNode] = []

    for node in graph.nodes.values():
        if node.type not in {"function", "method", "class"}:
            continue

        if node.name in DEFAULT_IGNORED_NAMES:
            continue

        decorators = set(node.metadata.get("decorators", []))
        if decorators.intersection({"app.route", "router.get", "router.post", "click.command"}):
            continue

        incoming_calls = graph.incoming(node.id, edge_types={"calls"})
        if not incoming_calls:
            candidates.append(node)

    return candidates
