# Part 1: The tests for the graph

*Walkthrough 22 · [Overview](0-overview.md) · Next: [Part 2, The tests for the ranking](2-rank-tests.md)*

## What they share

```python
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
```

Three small helpers. `link` makes a link with an invented proof. `graph_of("yeast dough", ...)` makes the ideas from a text with their names, and builds the graph. `lines` lists all lines, each with its start, its end and its kind.

## Dots

```python
def test_every_concept_is_a_node_even_without_links():
    graph = graph_of("yeast flour", link("yeast", "flour"))
    graph_without_links = graph_of("yeast flour")
    assert list(graph.nodes) == list(graph_without_links.nodes) == ["yeast", "flour"]
    assert graph.nodes["yeast"]["concept"] == Concept(name="yeast")
```

**What could go wrong:** an idea that nobody has linked isn't in the graph, and it vanishes from the map. The two graphs have the same dots, one with a link and one without. The last line checks that the concept itself is attached.

## Lines

```python
def test_direction_and_kind_are_kept():
    assert lines(graph_of("yeast dough", link("yeast", "dough"))) == [
        ("yeast", "dough", "is_part_of")
    ]
```

**What could go wrong:** the arrow is turned around, and the map says that dough is part of yeast.

```python
def test_the_same_link_from_two_pages_is_one_line_with_two_proofs():
    graph = graph_of("yeast dough", link("yeast", "dough"), link("yeast", "dough", site="b"))
    assert len(lines(graph)) == 1
    claims = graph.edges["yeast", "dough", "is_part_of"]["claims"]
    assert [claim.source_url for claim in claims] == ["https://a.example/", "https://b.example/"]
```

One line, with both addresses. **If it fails,** a proof has been lost:

```text
AssertionError: assert ['https://a.example/'] == ['https://a.e...//b.example/']
```

```python
def test_two_kinds_of_link_are_two_lines():
    graph = graph_of("yeast dough", link("yeast", "dough"), link("yeast", "dough", "is_used_for"))
    assert len(lines(graph)) == 2
```

"Is part of" and "is used for" are two statements, so there must be two lines.

```python
@pytest.mark.parametrize(("kind", "count"), [("is_related_to", 1), ("is_part_of", 2)])
def test_only_related_to_means_the_same_in_both_directions(kind, count):
    graph = graph_of("yeast dough", link("yeast", "dough", kind), link("dough", "yeast", kind))
    assert len(lines(graph)) == count
```

This runs twice. For "is related to", there and back is the same thing: one line. For "is part of", they're two different statements: two lines. If you only tested the first, a version that merges *everything* would pass.

## A wrong name

```python
def test_a_link_to_an_unknown_concept_is_an_error():
    with pytest.raises(ValueError, match="oven"):
        graph_of("yeast", link("yeast", "oven"))
```

There's no "oven". `match="oven"` checks that the error also names it, so that you'd know where to look. **If it fails:** `DID NOT RAISE ValueError`. Then networkx has quietly made an empty dot.

## Neighbours

```python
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
```

Yeast and dough are joined by three lines, in both directions. Dough must count once. Flour points to yeast, and counts as well, although the arrow comes from the other side. Salt has nobody.

**If it fails,** the number tells you which mistake it was. With 4, lines were counted. With 1, only one direction was.

**Next:** [Part 2, The tests for the ranking](2-rank-tests.md)
