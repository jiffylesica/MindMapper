# Reference for lecture 06

*[Overview](0-overview.md)*

Only for looking things up. Everything here is explained in the parts.

## Words

| Word | Meaning | Explained in |
|---|---|---|
| Graph | Dots, and lines between them | Part 1 |
| Node, edge | A dot; a line | Part 1 |
| Directed | The lines have a direction | Part 1 |
| Proxy | Something you can count, that stands for something you can't | Part 2 |
| Centrality | A measure of how central a dot is in a graph | Part 2 |
| Normalising | Bringing different counts to the same scale | Part 2 |
| Threshold | A limit that decides which side something falls on | Part 3 |
| Cap | The most that something can hold | Part 3 |

## Which number to change

All of them are under `[map]` in `config/MindMap.toml`.

| If the map... | Change |
|---|---|
| has too few ideas in the core | Lower `core_from` |
| has weak ideas in the core | Raise `core_from`, or lower `max_core` |
| is too crowded | Raise `shown_from`, or lower `max_outer` |
| puts well-connected ideas too far out | Lower `pages_weight` |

Change one at a time, and look at `placements` in `graph.json` before and after.

## Sources

Read on 2026-12-30, for networkx 3.7, which is the version we use:

- The kind of graph we use: https://networkx.org/documentation/stable/reference/classes/multidigraph.html
- Adding a line also adds missing dots: https://networkx.org/documentation/stable/reference/classes/generated/networkx.MultiDiGraph.add_edge.html
- Neighbours in both directions: https://networkx.org/documentation/stable/reference/generated/networkx.classes.function.all_neighbors.html
- PageRank: https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.link_analysis.pagerank_alg.pagerank.html
