from __future__ import annotations

from repo_graph_kit.graph import RepoGraph


def find_cycles(graph: RepoGraph, edge_types: set[str] | None = None) -> list[list[str]]:
    visited: set[str] = set()
    stack: set[str] = set()
    path: list[str] = []
    cycles: list[list[str]] = []

    def visit(node_id: str) -> None:
        visited.add(node_id)
        stack.add(node_id)
        path.append(node_id)

        for edge in graph.outgoing(node_id, edge_types=edge_types):
            target = edge.target

            if target not in visited:
                visit(target)
            elif target in stack:
                index = path.index(target)
                cycle = path[index:] + [target]
                if cycle not in cycles:
                    cycles.append(cycle)

        stack.remove(node_id)
        path.pop()

    for node_id in graph.nodes:
        if node_id not in visited:
            visit(node_id)

    return cycles
