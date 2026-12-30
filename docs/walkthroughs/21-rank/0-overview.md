# Walkthrough 21: the code of the ranking

*Before this: [Walkthrough 20, the code of the graph](../20-graph/0-overview.md) · After this: [Walkthrough 22, the tests for the graph and the ranking](../22-graph-and-rank-tests/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It explains what `src/MindMap/pipeline/rank.py` does and how its pieces fit together. The code is explained in two parts. Read parts 2 and 3 of [lecture 06](../../lectures/06-graph-and-rings/0-overview.md) first, because they explain *why* the rules are what they are.

## What the file does

It takes what `merge` found, and decides what the map shows and where. The result is saved as `graph.json`. That's the file that section 07 will draw.

```mermaid
flowchart TD
    m["MergedFindings"]:::input --> r["<b>rank</b><br/>leads the way"]:::work
    r --> s["<b>score_concepts</b><br/>how important?"]:::work
    s --> c["count_pages,<br/>count_neighbours"]:::work
    s --> pl["A list of placements,<br/>best score first"]:::input
    pl --> p["<b>place_in_rings</b><br/>which ring?"]:::work
    p --> out["RankedMap,<br/>saved as graph.json"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The two steps in the middle don't know anything about files or the diary. They take a list and give back a list. So you can try each one by itself, with invented numbers, and look at what comes out.

## The parts

| Part | What it explains |
|---|---|
| [1. Counting and scoring](1-counting-and-scoring.md) | The shapes of the result, and where the score comes from |
| [2. Rings and result](2-rings-and-result.md) | How the rings are filled, and what is saved |

## Does it work?

```bash
.venv/bin/python -m pytest tests/test_rank.py -q
```

All 17 tests pass. I broke `rank.py`, `graph.py` and the settings on purpose in 26 ways, and the tests noticed 24 at first. One gap was an idea without any definitions, which would have divided by zero. The other was the order of ideas with equal scores. Both have a test now.

**What we don't know yet** is whether the maps look right. That needs several real pages.

**Next:** [Part 1, Counting and scoring](1-counting-and-scoring.md)
