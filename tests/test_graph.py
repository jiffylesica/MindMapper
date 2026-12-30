"""Acceptance tests for section 06, first half: the graph. No model, no network."""
import pytest

from MindMap.pipeline.graph import build_graph, count_neighbours
from MindMap.schema import Claim, Concept, Link


def link(start, end, kind="is_part_of", site="a"):
    claim = Claim(statement="It says so.", source_url=f"https://{site}.example/", excerpt="so it is")
    return Link(from_concept=start, to_concept=end, link_type=kind, claim=claim)


def graph_of(names, *links):
    return build_graph([Concept(name=name) for name in names.split()], list(links))


def lines(graph):
    return list(graph.edges(keys=True))


def test_every_concept_is_a_node_even_without_links():
    graph = graph_of("yeast flour", link("yeast", "flour"))
    graph_without_links = graph_of("yeast flour")
    assert list(graph.nodes) == list(graph_without_links.nodes) == ["yeast", "flour"]
    assert graph.nodes["yeast"]["concept"] == Concept(name="yeast")


def test_direction_and_kind_are_kept():
    assert lines(graph_of("yeast dough", link("yeast", "dough"))) == [
        ("yeast", "dough", "is_part_of")
    ]


def test_the_same_link_from_two_pages_is_one_line_with_two_proofs():
    graph = graph_of("yeast dough", link("yeast", "dough"), link("yeast", "dough", site="b"))
    assert len(lines(graph)) == 1
    claims = graph.edges["yeast", "dough", "is_part_of"]["claims"]
    assert [claim.source_url for claim in claims] == ["https://a.example/", "https://b.example/"]


def test_two_kinds_of_link_are_two_lines():
    graph = graph_of("yeast dough", link("yeast", "dough"), link("yeast", "dough", "is_used_for"))
    assert len(lines(graph)) == 2


@pytest.mark.parametrize(("kind", "count"), [("is_related_to", 1), ("is_part_of", 2)])
def test_only_related_to_means_the_same_in_both_directions(kind, count):
    graph = graph_of("yeast dough", link("yeast", "dough", kind), link("dough", "yeast", kind))
    assert len(lines(graph)) == count


def test_a_link_to_an_unknown_concept_is_an_error():
    with pytest.raises(ValueError, match="oven"):
        graph_of("yeast", link("yeast", "oven"))


def test_neighbours_are_counted_once_in_either_direction():
    graph = graph_of(
        "yeast dough flour salt",
        link("yeast", "dough"),
        link("yeast", "dough", "is_used_for"),
        link("dough", "yeast"),
        link("flour", "yeast"),
    )
    assert count_neighbours(graph, "yeast") == 2
    assert count_neighbours(graph, "salt") == 0
