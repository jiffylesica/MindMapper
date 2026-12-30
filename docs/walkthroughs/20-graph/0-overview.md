# Walkthrough 20: the code of the graph

*Before this: [Lecture 06, From a list to a map](../../lectures/06-graph-and-rings/0-overview.md) · After this: [Walkthrough 21, the code of the ranking](../21-rank/0-overview.md) · [Reading guide](../../README.md)*

This explains `src/MindMap/pipeline/graph.py`. It's short, so it has no separate parts. The ideas behind it are in [part 1 of lecture 06](../../lectures/06-graph-and-rings/1-from-a-list-to-a-network.md).

## What the file does

Lists go in, and a graph comes out: a dot for each concept, and a line for each connection. It saves nothing and writes nothing in the diary. It's a helper for `rank`, which does both.

## The beginning

```python
"""Pipeline: graph (section 06). Turns the merged concepts and links into a network. No model.

Spec: docs/lectures/06-graph-and-rings/4-putting-it-together.md. Tests: tests/test_graph.py.
"""
import networkx as nx

from MindMap.schema import Concept, Link, LinkType
```

`import networkx as nx` gives the library a short name. Everybody who uses networkx calls it `nx`, so you'll find it like that in every example on the web.

## Making the graph

```python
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
```

**The dots.** `add_node(concept.name, concept=concept)` makes a dot. Its name is how we find it again. After the comma, we attach the whole `Concept` to it, like a card on a pin. So the definitions travel with the dot, and we don't need a second list.

An idea without any links gets a dot too. That's why the dots come first, and don't depend on the links.

**The check.** You know this trap from the lecture: networkx makes missing dots by itself. `name not in graph` asks whether the dot exists. If it doesn't, we raise a `ValueError`.

- **Why an error, and not a line in the diary?** `merge` has already left out all links that lead nowhere. So if one arrives here, our own code is broken. It's better to stop at once than to draw a wrong map.

**The kind.** `link.link_type.value` is the plain text, such as `is_part_of`. It becomes the `key` of the line. Two lines between the same dots with different keys are two different statements.

**"Is related to".** If the line is of that kind, and there's already one in the opposite direction, we turn ours around. Then it's found as the same line in the next step.

**One line, several proofs.** `has_edge` asks if this line exists already. If it does, we add our claim to its list. If not, we make the line, with a list that holds one claim. `graph.edges[start, end, kind]` is the way to reach what's attached to a line.

- **The alternative I rejected** is to add a line for each link, and let networkx number them. Then a connection found on five pages would be five lines, and something later would have to put them together again.

## Counting neighbours

```python
def count_neighbours(graph: nx.MultiDiGraph, name: str) -> int:
    """Count the different concepts that this one is connected to, in either direction."""
    return len(set(nx.all_neighbors(graph, name)))
```

`nx.all_neighbors` gives the dots at the other end of each line, whichever way the arrow points. If there are lines in both directions, it gives the same dot twice. Its documentation says so. `set` keeps each only once, and `len` counts them.

- **A trap:** `graph.degree(name)` looks like the same thing, and it's shorter. But it counts *lines*. Three lines to one neighbour would count as three.

## Run it yourself

Before you run this, try to say what the two numbers will be:

```python
import networkx as nx
from MindMap.pipeline.graph import count_neighbours

graph = nx.MultiDiGraph()
graph.add_edge("yeast", "dough", key="is_part_of")
graph.add_edge("yeast", "dough", key="is_used_for")
graph.add_edge("salt", "dough", key="is_part_of")
print(count_neighbours(graph, "dough"), graph.degree("dough"))
```
```text
2 3
```

Two neighbours, yeast and salt, but three lines.

**Something to try:** add a line from `dough` to `yeast`, with the key `is_related_to`. Which of the two numbers changes?

<details><summary>What happens</summary>

Only the second one: `2 4`. Yeast was a neighbour already.

</details>

**Can you explain it?**

- What is attached to a dot, and what to a line?
- Why do we check the names ourselves?
- Why do we count neighbours, and not lines?
