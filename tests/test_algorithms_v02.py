from repo_graph_kit.algorithms import (
    degree_centrality,
    diff_graphs,
    strongly_connected_components,
    topological_sort,
)
from repo_graph_kit.graph import RepoGraph
from repo_graph_kit.models import GraphEdge, GraphNode


def make_graph(edges):
    graph = RepoGraph()
    for source, target, edge_type in edges:
        graph.add_node(GraphNode(id=source, type="test", name=source))
        graph.add_node(GraphNode(id=target, type="test", name=target))
        graph.add_edge(GraphEdge(source=source, target=target, type=edge_type))
    return graph


def test_strongly_connected_components():
    graph = make_graph([
        ("a", "b", "imports"),
        ("b", "c", "imports"),
        ("c", "a", "imports"),
        ("c", "d", "imports"),
    ])

    components = strongly_connected_components(graph, edge_types={"imports"})

    assert components == [["a", "b", "c"]]


def test_topological_sort_returns_none_for_cycle():
    graph = make_graph([
        ("a", "b", "imports"),
        ("b", "a", "imports"),
    ])

    assert topological_sort(graph, edge_types={"imports"}) is None


def test_topological_sort_for_dag():
    graph = make_graph([
        ("a", "b", "imports"),
        ("b", "c", "imports"),
    ])

    result = topological_sort(graph, edge_types={"imports"})

    assert result is not None
    assert result.index("a") < result.index("b") < result.index("c")


def test_degree_centrality():
    graph = make_graph([
        ("a", "b", "calls"),
        ("a", "c", "calls"),
        ("b", "c", "calls"),
    ])

    scores = degree_centrality(graph, edge_types={"calls"})

    assert scores["a"]["out_degree"] == 2
    assert scores["c"]["in_degree"] == 2


def test_diff_graphs():
    previous = make_graph([("a", "b", "calls")])
    current = make_graph([("a", "b", "calls"), ("b", "c", "calls")])

    diff = diff_graphs(previous, current)

    assert "c" in diff.added_nodes
    assert ("b", "c", "calls") in diff.added_edges
