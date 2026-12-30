# Part 1: From a list to a network

*Lecture 06 · [Overview](0-overview.md) · Next: [Part 2, What makes an idea important?](2-what-makes-an-idea-important.md)*

**The question for this part:** how do we store ideas and their connections, so that we can count them?

## The trouble with a list

We have a list of ideas, and a list of links. Now ask a simple question: *which ideas is dough connected to?*

With two lists, you'd go through all the links and look for "dough", on the left side and on the right side. Then you'd remove what you found twice. It works. But we'll ask this kind of question for every idea, and later sections will ask harder ones. So it pays to store things in a form that's made for it.

## Dots and lines

Draw it on paper. Each idea is a dot, and each link is a line between two dots. That's all there is to it, and it has a name: a **graph**. The dots are called **nodes**, and the lines are called **edges**. (It has nothing to do with the graphs that show temperatures or prices.)

Python has a well-known library for this, called **networkx**. Let's put some of our bread ideas in it:

```python
import networkx as nx

graph = nx.MultiDiGraph()
graph.add_edge("yeast", "dough", key="is_part_of")
graph.add_edge("gluten", "dough", key="is_part_of")
graph.add_edge("kneading", "gluten", key="is_used_for")

print(list(graph.nodes))
print(list(graph.successors("gluten")))
print(list(graph.predecessors("gluten")))
```
```text
['yeast', 'dough', 'gluten', 'kneading']
['dough']
['kneading']
```

The word `MultiDiGraph` looks frightening, but it's three small words. We need each of them:

- **Graph:** dots and lines.
- **Di** stands for *directed*: a line has a direction, like an arrow. "Yeast is part of dough" is true. "Dough is part of yeast" isn't. So we have to know which way it points. `successors` are the dots that the arrows lead to, and `predecessors` are the ones they come from.
- **Multi:** there may be several lines between the same two dots. Yeast *is part of* dough, and it *is used for* dough. Those are two different statements. The `key` tells them apart, and we use the kind of link for it.

## The same line from two pages

Suppose that two pages both say that yeast is part of dough. Should there be two lines?

On the map, that would only be clutter: it's one connection. But we don't want to throw away the second page, because it's a second proof. So there's one line, and it carries both proofs:

```python
from MindMap.pipeline.graph import build_graph
from MindMap.schema import Claim, Concept, Link

def link(start, end, site, kind="is_part_of"):
    claim = Claim(
        statement=f"{start}: {kind}: {end}", source_url=f"https://{site}.example/", excerpt="..."
    )
    return Link(from_concept=start, to_concept=end, link_type=kind, claim=claim)

graph = build_graph(
    [Concept(name="yeast"), Concept(name="dough")],
    [link("yeast", "dough", "baking"), link("yeast", "dough", "school")],
)
for start, end, kind, claims in graph.edges(keys=True, data="claims"):
    print(start, kind, end, [claim.source_url for claim in claims])
```
```text
yeast is_part_of dough ['https://baking.example/', 'https://school.example/']
```

There's one special case. For the kind "is related to", the direction means nothing. If one page says that bread is related to butter, and another says that butter is related to bread, they've said the same thing. So those two become one line as well. For all other kinds, the direction matters, and they stay apart.

## A trap: dots that appear from nowhere

Look again at the first example. We never told networkx that there's a dot called "yeast". We only added a line, and it made the dots by itself. That's practical, and it's dangerous:

```python
import networkx as nx

graph = nx.MultiDiGraph()
graph.add_node("dough", definition="Flour and water, mixed.")
graph.add_edge("yeats", "dough", key="is_part_of")

for name, details in graph.nodes(data=True):
    print(name, details)
```
```text
dough {'definition': 'Flour and water, mixed.'}
yeats {}
```

One typing mistake, and there's a new idea called "yeats", without a definition and without a source. Nobody would notice until it stands on the map. That would break our promise that everything on it can be traced.

`merge` makes sure that links only point to known ideas, so this shouldn't happen. But "shouldn't" isn't "can't". So before we add a line, we check that both dots exist, and stop with an error if one doesn't. Here an error is right, and not a line in the diary, because it would mean that our own code is broken.

## Where this leaves us

Our ideas and links are now a graph. Asking "what is dough connected to?" is one line of code. Each line on the map keeps its direction, its kind, and every page that supports it.

**What is *not* solved.** All the dots are still equal. The graph knows that dough has four neighbours and the scoring blade has none, but it doesn't say what that means.

**Next:** [Part 2, What makes an idea important?](2-what-makes-an-idea-important.md)
