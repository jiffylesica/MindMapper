# Part 4: Putting it together

*Lecture 06 · [Overview](0-overview.md) · Previous: [Part 3](3-from-scores-to-rings.md)*

**The question for this part:** what exactly did we build?

## The journey

```mermaid
flowchart TD
    m["MergedFindings,<br/>from section 05"]:::input --> b["<b>build_graph</b><br/>dots and lines"]:::work
    b --> s["<b>score_concepts</b><br/>counts, then a score"]:::work
    s --> p["<b>place_in_rings</b><br/>limits and sizes"]:::work
    set["[map] in the settings"]:::input --> s
    set --> p
    p --> r["<b>RankedMap</b>,<br/>saved as graph.json"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

One function, `rank`, does all of it. `build_graph` has its own file, because section 07 or a later idea may need the graph for something else.

## The bread example, from beginning to end

This is the table from the overview, run through the real code with your settings:

```python
import tempfile
from pathlib import Path
from MindMap.config import load_settings
from MindMap.pipeline.merge import MergedFindings
from MindMap.pipeline.rank import rank
from MindMap.schema import Claim, Concept, Definition, Link

pages = {"dough": 10, "yeast": 8, "gluten": 5, "kneading": 4, "crumb": 2, "scoring blade": 1}
links = [("yeast", "dough"), ("gluten", "dough"), ("kneading", "dough"),
         ("kneading", "gluten"), ("crumb", "dough"), ("crumb", "gluten")]

concepts = [
    Concept(name=name, definitions=[
        Definition(text="...", excerpt="...", source_url=f"https://page{n}.example/", trust_tier=5)
        for n in range(count)
    ])
    for name, count in pages.items()
]
claim = Claim(statement="...", source_url="https://page0.example/", excerpt="...")
merged = MergedFindings(
    concepts=concepts,
    people=[],
    links=[Link(from_concept=a, to_concept=b, link_type="is_part_of", claim=claim) for a, b in links],
)

result = rank(merged, Path(tempfile.mkdtemp()), settings=load_settings().map, reason="practice")
for item in result.placements:
    print(f"{item.name:14} {item.importance:<6} {item.ring.value if item.ring else '-':6} {item.why}")
print(len(result.concepts), "ideas and", len(result.connections), "connections on the map")
```
```text
dough          1.0    core   by its score
yeast          0.635  core   by its score
gluten         0.575  inner  by its score
kneading       0.43   inner  by its score
crumb          0.29   outer  by its score
scoring blade  0.07   -      left out: the score is too low
5 ideas and 6 connections on the map
```

The scores are the ones that we worked out by hand in part 2.

## The exact description

This is the short version, for when you're reading the code.

**`build_graph(concepts, links)`** returns a `MultiDiGraph`. Each concept is a node, with the whole `Concept` attached. Each connection is an edge with its kind as the key, and a list of `claims`. "Is related to" has no direction. A link to an unknown concept is a `ValueError`.

**`rank(merged, run_dir, *, settings, reason)`** returns a `RankedMap`:

1. Build the graph.
2. Score each concept: `pages_weight` × (its pages ÷ the most pages) + the rest of the weight × (its neighbours ÷ the most neighbours). Round to three decimals.
3. Sort by score, then pages, then name. Give out the rings by the limits and sizes.
4. Keep the concepts that have a ring, and the connections with both ends on the map. Keep the first `max_people` people.
5. Save it as `graph.json`. Write one diary line, with the settings that were used and the placement of *every* concept.

**`RankedMap`** has five boxes: `concepts` (with ring and importance filled in), `people`, `connections`, `placements` (for every concept, also those left out) and `people_left_out`.

**The settings** are under `[map]` in `config/MindMap.toml`. The limits must be in order, or the program refuses to start.

```bash
.venv/bin/python -m pytest tests/test_graph.py tests/test_rank.py -q
```

## Choices, and what we gave up

| Choice | Whose | What we gave up |
|---|---|---|
| 70% pages, 30% links | Yours | Well-connected ideas on few pages stay further out |
| The score decides the ring | Yours | The size of the core differs from map to map |
| A lowest score, and a largest size for each ring | Yours | A complete map. What's left out is in the diary |
| The limits and sizes themselves | Mine, for now | Nothing yet. They're waiting for a real map |
| Compare with the highest count in the run | Mine | You can't compare scores between two maps |
| Move outward when a ring is full | Mine | An idea can be in the inner ring although its score says core |

If you disagree with one of mine, say so. Each is a small change.

## Where this leaves us

| The problem | How we deal with it | What's left |
|---|---|---|
| A list doesn't show connections | A graph | Nothing |
| A wrong name makes an empty dot | An error | Nothing |
| "Important" can't be measured | Two signs that can be counted | They're only signs |
| A score isn't a place | Limits, written down in the settings | We don't know yet if they're good |
| Everything lands in the middle | Each ring has a largest size | With very few pages, chance and the alphabet decide |

**What we haven't tried:** a real map from several pages. For the one real page that we have, the code works, but the rings mean nothing, because every idea is on the same single page. We need at least a handful of pages. That's also the first real test for `merge`.

**Can you explain it?** If you'd like to check yourself, try answering these aloud:

- Why do we count pages, and not definitions?
- Yeast has a score of 0.635. What does that mean, and what doesn't it?
- Why isn't it enough to have only limits? Why isn't it enough to have only sizes?
- An idea that you expected isn't on the map. Where do you look?
- Why does a link to an unknown idea stop the program, when so many other problems only go in the diary?

**What's next:** the walkthroughs show the code itself: [the graph](../../walkthroughs/20-graph/0-overview.md), [the ranking](../../walkthroughs/21-rank/0-overview.md), and [the tests](../../walkthroughs/22-graph-and-rank-tests/0-overview.md). Section 07 takes `graph.json` and draws it.
