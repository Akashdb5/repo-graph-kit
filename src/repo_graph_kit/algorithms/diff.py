from __future__ import annotations

from dataclasses import dataclass

from repo_graph_kit.graph import RepoGraph


@dataclass(frozen=True)
class GraphDiff:
    added_nodes: list[str]
    removed_nodes: list[str]
    added_edges: list[tuple[str, str, str]]
    removed_edges: list[tuple[str, str, str]]

    def to_dict(self) -> dict:
        return {
            "added_nodes": self.added_nodes,
            "removed_nodes": self.removed_nodes,
            "added_edges": [
                {"source": source, "target": target, "type": edge_type}
                for source, target, edge_type in self.added_edges
            ],
            "removed_edges": [
                {"source": source, "target": target, "type": edge_type}
                for source, target, edge_type in self.removed_edges
            ],
        }


def diff_graphs(previous: RepoGraph, current: RepoGraph) -> GraphDiff:
    previous_nodes = set(previous.nodes)
    current_nodes = set(current.nodes)

    previous_edges = previous.edge_key_set()
    current_edges = current.edge_key_set()

    return GraphDiff(
        added_nodes=sorted(current_nodes - previous_nodes),
        removed_nodes=sorted(previous_nodes - current_nodes),
        added_edges=sorted(current_edges - previous_edges),
        removed_edges=sorted(previous_edges - current_edges),
    )
