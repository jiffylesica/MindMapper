# Lecture 06: From a list to a map

*Before this: [Walkthrough 19, choosing a model](../../walkthroughs/19-model-choice/0-overview.md) · After this: [Walkthrough 20, the code of the graph](../../walkthroughs/20-graph/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It tells you what section 06 is for, shows the problem on a small example, and explains how the four parts fit together. Read this first, then take the parts one at a time.

## Where we are

After section 05, we have one file, `merged.json`. In it are all the ideas that our run found, each one once, with its definitions and their proof. There are also people, and links that say how ideas belong together.

But it's a list. Imagine you're new to baking bread, and somebody hands you this:

> kneading · scoring blade · yeast · crumb · gluten · dough

Everything on it is true. And it doesn't help you at all, because it doesn't tell you **where to begin**.

## Do it by hand

Suppose that we read ten pages about bread. This is what we counted. ("Connected to" means how many other ideas on the list it has a link with.)

| Idea | On how many pages? | Connected to |
|---|---|---|
| dough | 10 | 4 |
| yeast | 8 | 1 |
| gluten | 5 | 3 |
| kneading | 4 | 2 |
| crumb | 2 | 2 |
| scoring blade | 1 | 0 |

Which of these would you put in the middle of a map? Which at the edge? Which would you leave out? Take a minute before you go on.

You probably put dough in the middle, and left out the scoring blade. Those are easy. But what about yeast and gluten? Yeast is on more pages, but gluten has more connections. To decide, you need a rule. And as soon as it's a rule, a program can follow it, and you can explain it.

## What this section does

It answers three questions, one after the other:

```mermaid
flowchart TD
    m["A list of ideas<br/>and links"]:::input --> p1["<b>Part 1</b><br/>What is connected to what?"]:::work
    p1 --> p2["<b>Part 2</b><br/>How important is each idea?"]:::work
    p2 --> x["Problem: a number<br/>isn't a place on a map"]:::bad
    x --> p3["<b>Part 3</b><br/>Which ring does it go in,<br/>and what is left out?"]:::work
    p3 --> p4["<b>Part 4</b><br/>Put it together in code"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| Part | The question it answers |
|---|---|
| [1. From a list to a network](1-from-a-list-to-a-network.md) | How do we store ideas and their connections, so that we can count them? |
| [2. What makes an idea important?](2-what-makes-an-idea-important.md) | How do you turn "important" into a number? |
| [3. From scores to rings](3-from-scores-to-rings.md) | How does a number become a place on the map? |
| [4. Putting it together](4-putting-it-together.md) | What exactly did we build? |

The [reference page](reference.md) is only for looking things up.

## Practical things

- **What exists already:** `graph.py` and `rank.py` in `src/MindMap/pipeline/`, with 25 tests that pass. The walkthroughs are listed at the end of part 4.
- **Cost:** nothing. This section never asks a model. The same input always gives the same map.
- **What you decided:** importance is mostly pages (70%) and partly links (30%). The score decides the ring. Weak ideas are left out, and each ring has a largest size.
- **The examples:** all code was run, and the output is real. Each piece can be run by itself. The ten pages about bread are invented.

**Next:** [Part 1, From a list to a network](1-from-a-list-to-a-network.md)
