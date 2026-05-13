from pathlib import Path

from repo_graph_kit import build_python_repo_graph


def test_build_python_repo_graph(tmp_path: Path):
    app = tmp_path / "app.py"
    app.write_text(
        '''
import os

def helper():
    return os.getcwd()

def main():
    return helper()
''',
        encoding="utf-8",
    )

    graph = build_python_repo_graph(tmp_path)

    assert "module:app" in graph.nodes
    assert "function:app.helper" in graph.nodes
    assert any(edge.type == "calls" for edge in graph.edges)
