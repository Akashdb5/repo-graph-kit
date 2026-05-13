from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

from repo_graph_kit.models import GraphEdge, GraphNode


class RepoGraph:
    def __init__(self) -> None:
        self.nodes: dict[str, GraphNode] = {}
        self.edges: list[GraphEdge] = []
        self.adj: dict[str, list[GraphEdge]] = defaultdict(list)
        self.rev_adj: dict[str, list[GraphEdge]] = defaultdict(list)

    def add_node(self, node: GraphNode) -> None:
        if node.id not in self.nodes:
            self.nodes[node.id] = node

    def add_edge(self, edge: GraphEdge) -> None:
        # Ensure both endpoints exist, even if a builder created the edge first.
        if edge.source not in self.nodes:
            self.add_node(GraphNode(id=edge.source, type="unknown", name=edge.source))
        if edge.target not in self.nodes:
            self.add_node(GraphNode(id=edge.target, type="unknown", name=edge.target))

        self.edges.append(edge)
        self.adj[edge.source].append(edge)
        self.rev_adj[edge.target].append(edge)

    def outgoing(self, node_id: str, edge_types: set[str] | None = None) -> list[GraphEdge]:
        edges = self.adj.get(node_id, [])
        if edge_types is None:
            return list(edges)
        return [edge for edge in edges if edge.type in edge_types]

    def incoming(self, node_id: str, edge_types: set[str] | None = None) -> list[GraphEdge]:
        edges = self.rev_adj.get(node_id, [])
        if edge_types is None:
            return list(edges)
        return [edge for edge in edges if edge.type in edge_types]

    def dfs(self, start: str, edge_types: set[str] | None = None) -> list[str]:
        visited: set[str] = set()
        result: list[str] = []

        def visit(node_id: str) -> None:
            if node_id in visited:
                return
            visited.add(node_id)
            result.append(node_id)

            for edge in self.outgoing(node_id, edge_types=edge_types):
                visit(edge.target)

        visit(start)
        return result

    def bfs_shortest_path(
        self,
        start: str,
        target: str,
        edge_types: set[str] | None = None,
    ) -> list[str] | None:
        queue: deque[tuple[str, list[str]]] = deque([(start, [start])])
        visited = {start}

        while queue:
            node_id, path = queue.popleft()

            if node_id == target:
                return path

            for edge in self.outgoing(node_id, edge_types=edge_types):
                if edge.target not in visited:
                    visited.add(edge.target)
                    queue.append((edge.target, path + [edge.target]))

        return None

    def nodes_by_type(self, node_type: str) -> list[GraphNode]:
        return [node for node in self.nodes.values() if node.type == node_type]

    def edge_key_set(self) -> set[tuple[str, str, str]]:
        return {(edge.source, edge.target, edge.type) for edge in self.edges}

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": [node.to_dict() for node in sorted(self.nodes.values(), key=lambda n: n.id)],
            "edges": [edge.to_dict() for edge in sorted(self.edges, key=lambda e: (e.source, e.target, e.type, e.line or 0))],
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "RepoGraph":
        graph = cls()

        for node_payload in payload.get("nodes", []):
            graph.add_node(GraphNode(**node_payload))

        for edge_payload in payload.get("edges", []):
            graph.add_edge(GraphEdge(**edge_payload))

        return graph
