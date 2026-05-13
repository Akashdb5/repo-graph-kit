from __future__ import annotations

from dataclasses import dataclass

from repo_graph_kit.algorithms import (
    find_dead_code_candidates,
    strongly_connected_components,
    top_central_nodes,
)
from repo_graph_kit.graph import RepoGraph


@dataclass
class GraphFinding:
    id: str
    title: str
    severity: str
    confidence: str
    message: str
    node_id: str | None = None
    path: list[str] | None = None
    metadata: dict | None = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "severity": self.severity,
            "confidence": self.confidence,
            "message": self.message,
            "node_id": self.node_id,
            "path": self.path,
            "metadata": self.metadata or {},
        }


def analyze_graph(graph: RepoGraph) -> list[GraphFinding]:
    findings: list[GraphFinding] = []

    for component in strongly_connected_components(graph, edge_types={"imports"}):
        findings.append(GraphFinding(
            id="GRAPH001",
            title="Circular import dependency cluster detected",
            severity="medium",
            confidence="high",
            message=f"{len(component)} modules are mutually dependent through imports.",
            path=component,
            metadata={"component_size": len(component)},
        ))

    for node in find_dead_code_candidates(graph):
        findings.append(GraphFinding(
            id="GRAPH002",
            title="Possible dead code",
            severity="low",
            confidence="medium",
            message=f"{node.type.title()} '{node.name}' has no detected internal callers.",
            node_id=node.id,
            metadata={"file": node.file, "line": node.line},
        ))

    for node_id, score in top_central_nodes(graph, limit=5, edge_types={"imports", "calls"}):
        if score["total_degree"] >= 5:
            findings.append(GraphFinding(
                id="GRAPH003",
                title="Highly connected node",
                severity="info",
                confidence="medium",
                message=f"{node_id} is highly connected and may have a large blast radius.",
                node_id=node_id,
                metadata=score,
            ))

    return findings
