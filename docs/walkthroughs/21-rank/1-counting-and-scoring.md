# Part 1: Counting and scoring

*Walkthrough 21 · [Overview](0-overview.md) · Next: [Part 2, Rings and result](2-rings-and-result.md)*

## The beginning

```python
"""Pipeline: rank (section 06). Scores the concepts and puts them in rings. No model.

Spec: docs/lectures/06-graph-and-rings/4-putting-it-together.md. Tests: tests/test_rank.py.
"""
from pathlib import Path

import networkx as nx

from MindMap.config import MapSettings
from MindMap.pipeline.graph import build_graph, count_neighbours
from MindMap.pipeline.merge import MergedFindings
from MindMap.schema import Claim, Concept, LinkType, Person, Ring, StrictModel
from MindMap.trace import write_trace_event
```

`MapSettings` comes from `config.py`. It holds your weights, limits and sizes, and it has checked them already. If the limits were in the wrong order, for example, the program would have stopped before it came here.

## The shapes of the result

```python
class Placement(StrictModel):
    """Why a concept is where it is: what was counted, the score, and the reason."""

    name: str
    pages: int
    neighbours: int
    importance: float
    ring: Ring | None  # None: left out of the map
    why: str
```

This is the heart of the file. A `Placement` answers the question "why is this idea here?". It keeps what was counted, the score that came from it, the ring, and a reason in words. If `ring` is `None`, the idea isn't on the map.

- **Why keep the counts, when we have the score?** Because you should be able to do the sum again. From 0.635 alone, nobody can tell where it came from. With "8 pages, 1 neighbour", you can.

```python
class Connection(StrictModel):
    """One line on the map, with every page that supports it."""

    from_concept: str
    to_concept: str
    link_type: LinkType
    claims: list[Claim]
```

One line on the map. It's a little different from the `Link` in our schema. A `Link` has one claim. A `Connection` has a list, because several pages may support it.

```python
class RankedMap(StrictModel):
    """What the map shows, and a placement for every concept, also those left out."""

    concepts: list[Concept]
    people: list[Person]
    connections: list[Connection]
    placements: list[Placement]
    people_left_out: list[str]
```

Everything that the map needs, in one file. `concepts` has only what's shown. `placements` has all of them, also those left out.

## Counting pages

```python
def count_pages(concept: Concept) -> int:
    """Count the different pages that define this concept."""
    return len({definition.source_url for definition in concept.definitions})
```

The curly brackets make a set of addresses, so each page counts once, even if it has three definitions.

## Scoring

```python
def score_concepts(graph: nx.MultiDiGraph, pages_weight: float) -> list[Placement]:
    """Score every concept from 0 to 1, the most important first. Rings come later."""
    counts = {
        name: (count_pages(concept), count_neighbours(graph, name))
        for name, concept in graph.nodes(data="concept")
    }
```

`counts` is a dictionary, from the name of an idea to its two numbers. `graph.nodes(data="concept")` goes through all dots, and gives the name and the `Concept` that we attached in `build_graph`.

```python
    # Each count is compared with the highest one. "or 1" avoids dividing by zero.
    most_pages = max((pages for pages, _ in counts.values()), default=0) or 1
    most_neighbours = max((neighbours for _, neighbours in counts.values()), default=0) or 1
```

These two lines find the highest counts. There are two small safety nets in each.

`default=0` is for a run without any ideas. `max` of nothing is an error in Python, and `default` says what to give instead.

`or 1` is for when the highest count is zero, for example because nobody found any links. We divide by this number in a moment, and dividing by zero is an error. `0 or 1` gives 1. So everyone gets 0 divided by 1, which is 0. That's right: without links, nobody gets points for links.

```python
    placements = []
    for name, (pages, neighbours) in counts.items():
        score = pages_weight * pages / most_pages
        score += (1 - pages_weight) * neighbours / most_neighbours
        placements.append(
            Placement(
                name=name,
                pages=pages,
                neighbours=neighbours,
                importance=round(score, 3),
                ring=None,
                why="",
            )
        )
```

This is the formula from the lecture. `pages_weight` is 0.7, and `1 - pages_weight` is the rest.

`round(score, 3)` cuts it to three decimals. Computers calculate with tiny errors, and something like `0.6349999999` could come out. Rounding removes that, so that the number you see is the number that decides.

`ring=None` and `why=""` are empty for now. The next step fills them in.

```python
    # Equal scores: more pages first, then by name, so that the order never changes.
    return sorted(
        placements, key=lambda item: (-item.importance, -item.pages, item.name.casefold())
    )
```

This sorts the list. `key` says what to compare: three things, one after the other. The first is the score. The minus sign turns the order around, so that the highest comes first. Only if two scores are equal does the second count, which is the number of pages. And only if that's equal too, the name.

`casefold` makes capitals and small letters the same. Without it, "Markov process" would come before "demand response", because computers put all capitals before all small letters. I noticed that on our real page.

- **Why does the order matter so much?** Because in part 2, the first in the list get the first places.

## Try it yourself

First work out the two scores by hand:

```python
from MindMap.pipeline.graph import build_graph
from MindMap.pipeline.rank import score_concepts
from MindMap.schema import Claim, Concept, Definition, Link

def idea(name, pages):
    return Concept(name=name, definitions=[
        Definition(text="...", excerpt="...", source_url=f"https://page{n}.example/", trust_tier=5)
        for n in range(pages)
    ])

claim = Claim(statement="...", source_url="https://page0.example/", excerpt="...")
graph = build_graph(
    [idea("yeast", 4), idea("dough", 2)],
    [Link(from_concept="yeast", to_concept="dough", link_type="is_part_of", claim=claim)],
)
for item in score_concepts(graph, pages_weight=0.7):
    print(item.name, item.pages, item.neighbours, item.importance)
```
```text
yeast 4 1 1.0
dough 2 1 0.65
```

Yeast has the most of both, so it gets the full score. Dough has half the pages (0.35) and as many neighbours as anyone (0.3).

**Something to change:** set `pages_weight` to `0.5`. What does dough get now? (0.75: half of 0.5, and all of the other 0.5.)

**Next:** [Part 2, Rings and result](2-rings-and-result.md)
