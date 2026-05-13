from __future__ import annotations

from repo_graph_kit.graph import RepoGraph


def strongly_connected_components(
    graph: RepoGraph,
    edge_types: set[str] | None = None,
    min_size: int = 2,
) -> list[list[str]]:
    index = 0
    stack: list[str] = []
    on_stack: set[str] = set()
    indexes: dict[str, int] = {}
    lowlinks: dict[str, int] = {}
    components: list[list[str]] = []

    def visit(node_id: str) -> None:
        nonlocal index

        indexes[node_id] = index
        lowlinks[node_id] = index
        index += 1
        stack.append(node_id)
        on_stack.add(node_id)

        for edge in graph.outgoing(node_id, edge_types=edge_types):
            target = edge.target
            if target not in indexes:
                visit(target)
                lowlinks[node_id] = min(lowlinks[node_id], lowlinks[target])
            elif target in on_stack:
                lowlinks[node_id] = min(lowlinks[node_id], indexes[target])

        if lowlinks[node_id] == indexes[node_id]:
            component: list[str] = []
            while True:
                item = stack.pop()
                on_stack.remove(item)
                component.append(item)
                if item == node_id:
                    break

            if len(component) >= min_size:
                components.append(sorted(component))

    for node_id in sorted(graph.nodes):
        if node_id not in indexes:
            visit(node_id)

    return sorted(components, key=lambda c: (-len(c), c))
