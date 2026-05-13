from __future__ import annotations

import argparse
import json
from pathlib import Path

from repo_graph_kit.algorithms import (
    diff_graphs,
    strongly_connected_components,
    top_central_nodes,
    topological_sort,
)
from repo_graph_kit.builders.python_repo import build_python_repo_graph
from repo_graph_kit.exporters import graph_from_json_file, graph_to_json, graph_to_mermaid
from repo_graph_kit.plugins.repo_graph_plugin import analyze_graph


def main() -> None:
    parser = argparse.ArgumentParser(prog="repo-graph")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="Build a graph for a Python repository.")
    scan.add_argument("path", help="Path to the Python repository.")
    scan.add_argument("--json", dest="json_path", help="Write graph JSON to this file.")
    scan.add_argument("--mermaid", dest="mermaid_path", help="Write Mermaid graph to this file.")
    scan.add_argument("--findings", dest="findings_path", help="Write graph findings JSON to this file.")
    scan.add_argument("--metrics", dest="metrics_path", help="Write graph metrics JSON to this file.")
    scan.add_argument("--max-mermaid-edges", type=int, default=250)

    diff = subparsers.add_parser("diff", help="Diff two graph JSON files.")
    diff.add_argument("previous_json")
    diff.add_argument("current_json")
    diff.add_argument("--json", dest="diff_json_path", help="Write graph diff JSON to this file.")

    args = parser.parse_args()

    if args.command == "scan":
        graph = build_python_repo_graph(args.path)
        findings = analyze_graph(graph)
        sccs = strongly_connected_components(graph, edge_types={"imports"})
        central_nodes = top_central_nodes(graph, limit=10, edge_types={"imports", "calls"})
        topo = topological_sort(graph, edge_types={"imports"})

        metrics = {
            "node_count": len(graph.nodes),
            "edge_count": len(graph.edges),
            "finding_count": len(findings),
            "import_scc_count": len(sccs),
            "has_import_cycles": bool(sccs),
            "topological_import_order_available": topo is not None,
            "top_central_nodes": [
                {"node_id": node_id, **score}
                for node_id, score in central_nodes
            ],
        }

        print(f"Nodes: {metrics['node_count']}")
        print(f"Edges: {metrics['edge_count']}")
        print(f"Findings: {metrics['finding_count']}")
        print(f"Import SCCs: {metrics['import_scc_count']}")

        if args.json_path:
            path = Path(args.json_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(graph_to_json(graph), encoding="utf-8")
            print(f"Wrote graph JSON: {path}")

        if args.mermaid_path:
            path = Path(args.mermaid_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(graph_to_mermaid(graph, max_edges=args.max_mermaid_edges), encoding="utf-8")
            print(f"Wrote Mermaid graph: {path}")

        if args.findings_path:
            path = Path(args.findings_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps([finding.to_dict() for finding in findings], indent=2),
                encoding="utf-8",
            )
            print(f"Wrote findings JSON: {path}")

        if args.metrics_path:
            path = Path(args.metrics_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
            print(f"Wrote metrics JSON: {path}")

    elif args.command == "diff":
        previous = graph_from_json_file(args.previous_json)
        current = graph_from_json_file(args.current_json)
        graph_diff = diff_graphs(previous, current)
        payload = graph_diff.to_dict()

        print(f"Added nodes: {len(graph_diff.added_nodes)}")
        print(f"Removed nodes: {len(graph_diff.removed_nodes)}")
        print(f"Added edges: {len(graph_diff.added_edges)}")
        print(f"Removed edges: {len(graph_diff.removed_edges)}")

        if args.diff_json_path:
            path = Path(args.diff_json_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            print(f"Wrote diff JSON: {path}")
        else:
            print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
