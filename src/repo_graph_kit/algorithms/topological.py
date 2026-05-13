from __future__ import annotations

from collections import deque

from repo_graph_kit.graph import RepoGraph


def topological_sort(graph: RepoGraph, edge_types: set[str] | None = None) -> list[str] | None:
    nodes = set(graph.nodes)
    indegree = {node_id: 0 for node_id in nodes}

    for edge in graph.edges:
        if edge_types and edge.type not in edge_types:
            continue
        indegree[edge.target] = indegree.get(edge.target, 0) + 1
        nodes.add(edge.source)
        nodes.add(edge.target)

    queue = deque(sorted([node for node in nodes if indegree.get(node, 0) == 0]))
    result: list[str] = []

    while queue:
        node_id = queue.popleft()
        result.append(node_id)

        for edge in graph.outgoing(node_id, edge_types=edge_types):
            indegree[edge.target] -= 1
            if indegree[edge.target] == 0:
                queue.append(edge.target)

    if len(result) != len(nodes):
        return None

    return result
