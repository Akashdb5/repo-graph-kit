from __future__ import annotations

import json
from pathlib import Path

from repo_graph_kit.graph import RepoGraph


def graph_to_json(graph: RepoGraph, indent: int = 2) -> str:
    return json.dumps(graph.to_dict(), indent=indent, sort_keys=True)


def graph_from_json_file(path: str | Path) -> RepoGraph:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return RepoGraph.from_dict(payload)
