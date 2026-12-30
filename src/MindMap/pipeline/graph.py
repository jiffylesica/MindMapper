"""Pipeline: graph (section 06). Turns the merged concepts and links into a network. No model.

Spec: docs/lectures/06-graph-and-rings/4-putting-it-together.md. Tests: tests/test_graph.py.
"""
import networkx as nx

from MindMap.schema import Concept, Link, LinkType


def build_graph(concepts: list[Concept], links: list[Link]) -> nx.MultiDiGraph:
    """Make one node for each concept and one edge for each connection between two concepts.

    The same connection from several pages becomes one edge that holds every proof.
    """
    graph = nx.MultiDiGraph()
    for concept in concepts:
        graph.add_node(concept.name, concept=concept)

    for link in links:
        start, end = link.from_concept, link.to_concept
        # Without this check, networkx would quietly add an empty node for an unknown name.
        for name in (start, end):
            if name not in graph:
                raise ValueError(f"A link names a concept that is not on the list: {name}")

        kind = link.link_type.value
        # "A is related to B" says the same as "B is related to A".
        if link.link_type == LinkType.IS_RELATED_TO and graph.has_edge(end, start, key=kind):
            start, end = end, start

        if graph.has_edge(start, end, key=kind):
            graph.edges[start, end, kind]["claims"].append(link.claim)
        else:
            graph.add_edge(start, end, key=kind, claims=[link.claim])
    return graph


def count_neighbours(graph: nx.MultiDiGraph, name: str) -> int:
    """Count the different concepts that this one is connected to, in either direction."""
    return len(set(nx.all_neighbors(graph, name)))
