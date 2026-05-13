from __future__ import annotations

from repo_graph_kit.graph import RepoGraph


def degree_centrality(graph: RepoGraph, edge_types: set[str] | None = None) -> dict[str, dict[str, int]]:
    scores: dict[str, dict[str, int]] = {}

    for node_id in graph.nodes:
        in_degree = len(graph.incoming(node_id, edge_types=edge_types))
        out_degree = len(graph.outgoing(node_id, edge_types=edge_types))
        scores[node_id] = {
            "in_degree": in_degree,
            "out_degree": out_degree,
            "total_degree": in_degree + out_degree,
        }

    return scores


def top_central_nodes(
    graph: RepoGraph,
    limit: int = 10,
    edge_types: set[str] | None = None,
) -> list[tuple[str, dict[str, int]]]:
    scores = degree_centrality(graph, edge_types=edge_types)
    return sorted(
        scores.items(),
        key=lambda item: (
            item[1]["total_degree"],
            item[1]["in_degree"],
            item[0],
        ),
        reverse=True,
    )[:limit]
