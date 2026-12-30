# Lecture 05: Verify and merge

*Before this: [Walkthrough 14, the tests for extraction](../../walkthroughs/14-extract-tests/0-overview.md) · After this: [Walkthrough 15, the code of verify](../../walkthroughs/15-verify/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It tells you what section 05 is for, shows the problem on a small example, and explains how the five parts fit together. Read this first, then take the parts one at a time.

## Where we are

In section 04, a model read one page and filled in cards: concepts, people, and links between concepts. On each card, it also copied the sentence that it relied on. We called the results *candidates*, because nobody had checked them.

Now we have two jobs left before we can draw a map.

## Two pages about bread

Suppose that we've read two pages about sourdough. The first is from a baking website:

> Bakers use a sourdough starter, a mix of flour and water[1] that has been left to ferment. The wild yeast in the starter makes the dough rise.

The second is from a baking school:

> A levain, also called a sourdough starter, is a living culture of wild yeast and bacteria.

And these are the cards that came back. (I wrote them myself, as an example. No model was asked.)

| Page | Name | Copied sentence |
|---|---|---|
| Baking | sourdough starter | "a mix of flour and water that has been left to ferment" |
| Baking | wild yeast | "The wild yeast in the starter makes the dough rise." |
| Baking | resting time | "It takes about seven days to make a starter." |
| School | levain | "is a living culture of wild yeast and bacteria" |

Take a minute and play the checker. Which cards would you throw out? And how many dots should there be on the map?

**The first job is to check.** "Resting time" has to go: its sentence isn't on the page. The other three are fine. But look closely at the first one. The page says "flour and water[1] that", with a footnote mark, and the card says "flour and water that". You accepted it without thinking. A program that compares letter by letter wouldn't.

**The second job is to combine.** You probably counted two dots, not three. The school page says that a levain and a sourdough starter are the same thing. So they should be one dot, with two definitions.

You did both jobs in your head, using common sense. This lecture is about turning that common sense into rules that a program can follow, and that you can explain.

## Why no model?

It would be easy to ask a model: "Is this quote on the page? Are these the same thing?" We don't, for three reasons.

A model can be wrong about its own work, and then the check is worth nothing. It costs money each time. And if somebody asks "why was this card thrown out?", the answer would be "the model thought so". With plain rules, the answer is a sentence such as "the quote is not on the page", and you can look for yourself.

So everything in this section is ordinary code. It costs nothing, and the same input always gives the same result.

## The five parts

```mermaid
flowchart TD
    c["Cards that nobody<br/>has checked"]:::input --> p1["<b>Part 1</b><br/>Is the quote on the page?"]:::work
    p1 --> x2["Problem: a real quote<br/>can still prove nothing"]:::bad
    x2 --> p2["<b>Part 2</b><br/>What else needs proof?"]:::work
    p2 --> x3["Problem: one idea,<br/>several cards"]:::bad
    x3 --> p3["<b>Part 3</b><br/>Which cards belong together?"]:::work
    p3 --> p4["<b>Part 4</b><br/>What does the joined<br/>concept keep?"]:::work
    p4 --> p5["<b>Part 5</b><br/>Put it together in code"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| Part | The question it answers |
|---|---|
| [1. Is the quote on the page?](1-is-the-quote-there.md) | When are two sentences "the same", if they aren't letter for letter? |
| [2. What else needs proof?](2-what-else-needs-proof.md) | What can still be made up on a card with a real quote? |
| [3. Which cards belong together?](3-which-cards-belong-together.md) | When are two names the same concept? |
| [4. What does the joined concept keep?](4-what-we-keep.md) | What happens to the definitions, the people and the links? |
| [5. Putting it together](5-putting-it-together.md) | What exactly did we build? |

The [reference page](reference.md) is only for looking things up.

## Practical things

- **What exists already:** `verify.py` and `merge.py` in `src/MindMap/pipeline/`, with 56 tests that pass. Walkthroughs: [verify](../../walkthroughs/15-verify/0-overview.md), [merge](../../walkthroughs/16-merge/0-overview.md) and [the tests](../../walkthroughs/17-verify-merge-tests/0-overview.md).
- **Cost:** nothing, now and later. This section never asks a model.
- **What you decided:** the map keeps the quote for every definition and person; names are joined only by spelling and by other names that a page states; and we don't guess yet whether a concept is contested.
- **The examples:** all code was run, and the output is real. Each piece of code can be run by itself.

**Next:** [Part 1, Is the quote on the page?](1-is-the-quote-there.md)
