# Part 2: Rings and result

*Walkthrough 21 · [Overview](0-overview.md) · Previous: [Part 1](1-counting-and-scoring.md)*

## Filling the rings

```python
def place_in_rings(scored: list[Placement], settings: MapSettings) -> list[Placement]:
    """Give each concept a ring by its score. What doesn't fit moves one ring outward."""
    rings = [
        (Ring.CORE, settings.core_from, settings.max_core),
        (Ring.INNER, settings.inner_from, settings.max_inner),
        (Ring.OUTER, settings.shown_from, settings.max_outer),
    ]
    used = {ring: 0 for ring, _, _ in rings}
```

`rings` puts the three rings in a row, from the inside to the outside. Each has its lowest score and its largest size. `used` counts how many places are taken, and starts at zero for each.

- **Why a list, and not three pieces of code?** The same thing happens for each ring. If it stood there three times, a mistake would have to be repaired three times.

```python
    placed = []
    for item in scored:
        if item.importance < settings.shown_from:
            placed.append(item.model_copy(update={"why": "left out: the score is too low"}))
            continue
```

We go through the ideas from the best score down. If a score is too low for the map, we note the reason and go on with the next. `model_copy` makes a copy of the placement with the new reason in it.

```python
        full = []
        for ring, lowest_score, largest_size in rings:
            if item.importance < lowest_score:
                continue
            if used[ring] < largest_size:
                used[ring] += 1
                why = f"moved outward: {' and '.join(full)} full" if full else "by its score"
                placed.append(item.model_copy(update={"ring": ring, "why": why}))
                break
            full.append(ring.value)
        else:
            placed.append(item.model_copy(update={"why": "left out: every ring is full"}))
    return placed
```

Now we try the rings, from the inside out. For each ring, there are three possibilities:

1. **The score is too low for it.** `continue` goes to the next ring.
2. **The score is high enough, and there's room.** The idea takes the place, we write down why, and `break` ends the search.
3. **The score is high enough, but the ring is full.** We remember its name in `full`, and go on to the next ring.

The reason depends on whether `full` has anything in it. If it's empty, the idea is where its score put it. If not, it has moved, and the reason names the rings that had no room.

**The `else` at the end belongs to the `for`,** not to an `if`. That's an unusual bit of Python. It means: "do this if the loop came to its end without a `break`". So it runs only if no ring had room.

- **A trap:** if you read it as the `else` of the `if` above, the code makes no sense. Look at how far it's moved in: exactly as far as `for`.

## The whole step

```python
def rank(
    merged: MergedFindings, run_dir: Path, *, settings: MapSettings, reason: str
) -> RankedMap:
    """Decide what the map shows and where; save it as graph.json and trace it."""
    # 1. Build the graph, score every concept and choose the rings.
    graph = build_graph(merged.concepts, merged.links)
    placements = place_in_rings(score_concepts(graph, settings.pages_weight), settings)
```

Two lines do the work of the whole section: build the graph, then score and place.

```python
    # 2. Keep the concepts that have a ring, the most important first.
    concepts = [
        graph.nodes[item.name]["concept"].model_copy(
            update={"ring": item.ring, "importance": item.importance}
        )
        for item in placements
        if item.ring is not None
    ]
```

Only ideas with a ring are kept. `graph.nodes[item.name]["concept"]` takes the card off its pin, and we make a copy with the ring and the score filled in. Those two boxes have been in the schema since section 01, and were empty until now.

```python
    # 3. Keep the connections whose two ends are both on the map.
    shown = {concept.name for concept in concepts}
    connections = [
        Connection(from_concept=start, to_concept=end, link_type=kind, claims=claims)
        for start, end, kind, claims in graph.edges(keys=True, data="claims")
        if start in shown and end in shown
    ]
```

A line needs a dot at both ends. If one of the two ideas was left out, the line goes too. Otherwise it would point into nothing.

```python
    # 4. People: those on the most pages first. Sorting keeps the order among equals.
    people = sorted(
        merged.people,
        key=lambda person: len({claim.source_url for claim in person.why_they_matter}),
        reverse=True,
    )
```

People are sorted by the number of different pages that mention them. If two are equal, they stay in the order in which they were found.

```python
    # 5. Save, then trace. Every placement goes in the diary, with its reason.
    result = RankedMap(
        concepts=concepts,
        people=people[: settings.max_people],
        connections=connections,
        placements=placements,
        people_left_out=[person.name for person in people[settings.max_people :]],
    )
    graph_file = "graph.json"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / graph_file).write_text(result.model_dump_json(indent=2), encoding="utf-8")
    write_trace_event(
        run_dir,
        step="rank",
        decided_by="code",
        decision="scored the concepts and chose the rings",
        reason=reason,
        inputs={"concepts": len(merged.concepts), "settings": settings.model_dump()},
        outputs={
            "graph_file": graph_file,
            "concepts": len(result.concepts),
            "people": len(result.people),
            "connections": len(result.connections),
            "placements": [item.model_dump(mode="json") for item in placements],
            "people_left_out": result.people_left_out,
        },
    )
    return result
```

`people[: settings.max_people]` is the first part of the list, up to the largest number, and `people[settings.max_people :]` is the rest.

Then the usual: save, then write in the diary. Two things in that diary line are worth knowing:

- **The settings are in it.** If you change a limit next week, you can still see which one made *this* map.
- **Every placement is in it,** also those of ideas that were left out. **The alternative I rejected** is to write down only the numbers in each ring. But the question that you'll ask is "why isn't *this* idea on my map?".

## Try it on something real

The result for our first real page is saved, so this is free. It needs the files in `runs/one-page`, which are only on your computer:

```python
import tempfile
from pathlib import Path
from MindMap.config import load_settings
from MindMap.pipeline.merge import merge
from MindMap.pipeline.rank import rank
from MindMap.pipeline.verify import VerifiedPage

file = next(Path("runs/one-page/by_model").glob("*sonnet*"))
page = VerifiedPage.model_validate_json(file.read_text())
run_dir = Path(tempfile.mkdtemp())
merged = merge([page], run_dir, reason="practice")
for item in rank(merged, run_dir, settings=load_settings().map, reason="practice").placements:
    print(item.importance, item.ring.value, item.name, "|", item.why)
```
```text
1.0 core artificial neural network | by its score
1.0 core demand forecasting | by its score
1.0 core demand response | by its score
1.0 core smart meter | by its score
0.7 core distributed intelligent agent | by its score
0.7 core load balancing | by its score
0.7 core Markov process | by its score
0.7 inner power system automation | moved outward: core full
0.7 inner self-healing | moved outward: core full
0.7 inner smart grid | moved outward: core full
0.7 inner wide area protection system | moved outward: core full
```

"Smart grid" isn't in the core of a page *about* smart grids! It isn't a mistake in the code. All the ideas are on the same single page, so the only difference is whether they have a link, and then the alphabet decides. This is what the lecture means by "with few pages, it means little".

**Something to change:** use `load_settings().map.model_copy(update={"max_core": 4})`. What do you expect? (The four with 1.0 stay in the core, and all the others move to the inner ring.)

**Can you explain it?**

- Why must the list be sorted before the rings are filled?
- What does `None` for a ring mean?
- What does the `else` after the `for` do?
- Why are the settings in the diary?

**Next:** [the walkthrough of the tests](../22-graph-and-rank-tests/0-overview.md)
