# Part 3: From scores to rings

*Lecture 06 · [Overview](0-overview.md) · Previous: [Part 2](2-what-makes-an-idea-important.md) · Next: [Part 4, Putting it together](4-putting-it-together.md)*

**The question for this part:** how does a number become a place on the map?

## Three rings

The map has a middle and two rings around it:

- **The core:** what you should learn first.
- **The inner ring:** what you need next, to understand it properly.
- **The outer ring:** what's good to know. People are here too.

Our scores run smoothly from 0 to 1. There's no gap between "core" and "not core". So wherever we draw a line, there will be an idea just above it and one just below, and they're nearly the same. That can't be avoided. What we can do is choose the line openly, and write it down.

## Rule 1: the score decides

You decided that the score chooses the ring. So we need three limits. These are my first guesses:

| Score | Where it goes |
|---|---|
| 0.6 or more | Core |
| 0.3 up to 0.6 | Inner ring |
| 0.1 up to 0.3 | Outer ring |
| Less than 0.1 | Left out |

A number like this is called a **threshold**. For our bread, it gives:

| Idea | Score | Ring |
|---|---|---|
| dough | 1.000 | core |
| yeast | 0.635 | core |
| gluten | 0.575 | inner |
| kneading | 0.430 | inner |
| crumb | 0.290 | outer |
| scoring blade | 0.070 | left out |

The strength of this rule is that a ring *means* something. If only two ideas stand out, the core has two. We don't fill it up with weaker ones to reach a number.

## What goes wrong with only this rule

Remember the page about smart grids. All eleven ideas scored 0.7 or more, so all eleven would be in the core, and the rings would be empty. A map where everything is in the middle has no middle.

And with forty pages, there could be sixty ideas above 0.1 in the outer ring. Nobody can read that.

## Rule 2: a ring can be full

So each ring also has a largest size. That's a **cap**: 7 ideas in the core, 18 in the inner ring, 20 in the outer one, and up to 10 people.

What happens to number eight, if its score is high enough for the core? You could leave it out, but that would be unfair: it's better than everything in the inner ring. So it moves **one ring outward**. If that ring is full too, it moves on. Only if every ring is full is it left out.

```mermaid
flowchart TD
    s["An idea with a score,<br/>the best ones first"]:::input --> q0{"At least 0.1?"}:::work
    q0 -->|no| out["Left out,<br/>with the reason"]:::bad
    q0 -->|yes| q1{"Score for the core,<br/>and room there?"}:::work
    q1 -->|yes| c["Core"]:::good
    q1 -->|no| q2{"Score for the inner ring,<br/>and room there?"}:::work
    q2 -->|yes| i["Inner ring"]:::good
    q2 -->|no| q3{"Room in the<br/>outer ring?"}:::work
    q3 -->|yes| o["Outer ring"]:::good
    q3 -->|no| out
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The order matters here. We begin with the highest score, so the best ideas get the first places. If two scores are equal, the one on more pages goes first, and after that, it's alphabetical. The alphabet has nothing to do with importance. But a rule that's a little silly and always the same is better than chance. Otherwise the same run could give two different maps.

## Watch both rules at work

Here are five ideas and very small rings, so that you can see them fill up:

```python
from MindMap.config import MapSettings
from MindMap.pipeline.rank import Placement, place_in_rings

settings = MapSettings(
    pages_weight=0.7, core_from=0.6, inner_from=0.3, shown_from=0.1,
    max_core=2, max_inner=1, max_outer=1, max_people=10,
)
scores = {"dough": 1.0, "yeast": 0.9, "gluten": 0.8, "kneading": 0.7, "crumb": 0.65}
scored = [
    Placement(name=name, pages=1, neighbours=0, importance=score, ring=None, why="")
    for name, score in scores.items()
]
for item in place_in_rings(scored, settings):
    print(f"{item.name:9} {item.importance:<5} {item.ring.value if item.ring else '-':6} {item.why}")
```
```text
dough     1.0   core   by its score
yeast     0.9   core   by its score
gluten    0.8   inner  moved outward: core full
kneading  0.7   outer  moved outward: core and inner full
crumb     0.65  -      left out: every ring is full
```

All five had a score for the core. Look at the last column: for each idea, it says *why* it is where it is.

## Left out isn't gone

An idea that isn't on the map is still in `merged.json`, with its definitions and proof. And the diary has its score and the reason. So if you miss something, you can find out what happened, and which number to change.

That matters more than it seems. The limits are guesses. When the first real map looks wrong, you'll want to turn the right knob, and not all of them at once.

## People

People don't get a score. They're always in the outer ring, as in your original idea. If there are more than ten, the ones that are mentioned on the most pages stay.

## Where this leaves us

The score decides the ring, weak ideas are left out, and no ring gets too full. Each idea has a reason for its place, in words.

**What is *not* solved.** We don't know if 0.6, 0.3 and 0.1 are good limits, or if 7 is the right size for a core. We've only seen one real page, and one page can't tell us. They're in `config/MindMap.toml`, so changing them doesn't touch the code.

**Next:** [Part 4, Putting it together](4-putting-it-together.md)
