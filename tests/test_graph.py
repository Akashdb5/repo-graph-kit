from repo_graph_kit.graph import RepoGraph
from repo_graph_kit.models import GraphEdge, GraphNode


def test_bfs_shortest_path():
    graph = RepoGraph()
    for node_id in ["a", "b", "c"]:
        graph.add_node(GraphNode(id=node_id, type="test", name=node_id))

    graph.add_edge(GraphEdge(source="a", target="b", type="calls"))
    graph.add_edge(GraphEdge(source="b", target="c", type="calls"))

    assert graph.bfs_shortest_path("a", "c") == ["a", "b", "c"]


def test_dfs():
    graph = RepoGraph()
    for node_id in ["a", "b", "c"]:
        graph.add_node(GraphNode(id=node_id, type="test", name=node_id))

    graph.add_edge(GraphEdge(source="a", target="b", type="calls"))
    graph.add_edge(GraphEdge(source="b", target="c", type="calls"))

    assert graph.dfs("a") == ["a", "b", "c"]
