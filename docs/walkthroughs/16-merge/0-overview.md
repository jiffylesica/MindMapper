# Walkthrough 16: the code of merge

*Before this: [Walkthrough 15, the code of verify](../15-verify/0-overview.md) · After this: [Walkthrough 17, the tests for verify and merge](../17-verify-merge-tests/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It explains what `src/MindMap/pipeline/merge.py` does and how its pieces fit together. The code is explained in two parts. Read parts 3 and 4 of [lecture 05](../../lectures/05-verify-and-merge/0-overview.md) first.

## What the file does

All verified pages go in. One set of concepts, people and links comes out, in which every concept and person is listed once. No model is asked, and nothing is downloaded.

`merge` itself is short. It passes the work to smaller functions, and each of those answers one question:

```mermaid
flowchart TD
    pages["Verified pages"]:::input --> g["<b>group_cards</b><br/>Which cards belong together?"]:::work
    g --> b["<b>build_concept</b><br/>What does a joined<br/>concept look like?"]:::work
    b --> n["<b>names_that_lead_to</b><br/>Which concept does<br/>a name mean now?"]:::work
    pages --> p["<b>merge_people</b><br/>Who is mentioned, and why?"]:::work
    n --> l["<b>merge_links</b><br/>Where do the links point now?"]:::work
    b --> out["MergedFindings,<br/>saved as merged.json"]:::good
    p --> out
    l --> out
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The links come last for a reason. You can only move a link to a joined concept when you know which concepts have been joined.

## The parts

| Part | What it explains |
|---|---|
| [1. Grouping the cards](1-grouping-the-cards.md) | How we decide which cards belong together |
| [2. Building the result](2-building-the-result.md) | How a group becomes a concept, and what happens to people and links |

## Does it work?

```bash
.venv/bin/python -m pytest tests/test_merge.py -q
```

All 23 tests pass. I broke the code on purpose in 21 ways, and the tests noticed 20. The last one taught me something: it was about two groups being exactly equal, and a comment of mine warned about that. But it can't happen, because cards with the same name are always in the same group. So the comment was wrong, and I made the code simpler.

**What we still don't know:** how many duplicates are left on a real map. That depends on how pages name things, and how often the model fills in other names.

**Next:** [Part 1, Grouping the cards](1-grouping-the-cards.md)
