# Part 2: What else needs proof?

*Lecture 05 · [Overview](../05-verify-and-merge.md) · Previous: [Part 1](1-is-the-quote-there.md) · Next: [Part 3, Which cards belong together?](3-which-cards-belong-together.md)*

**The question for this part:** what can still be made up on a card with a real quote?

## A quote that proves nothing

Imagine a card that says "Sourdough is healthier than other bread", and as its proof: "the dough".

Is "the dough" on the page? Yes. Word for word. It's on almost every page about bread. So the check from part 1 says that all is well.

This is a loophole, and a model doesn't have to be dishonest to fall into it. If it can't find a supporting sentence, a few words that are certainly on the page are an easy way to fill in the box.

So we ask for at least **three words**. Why three? Short sentences can be real evidence: "Yeast eats sugar" has three words and says something. With two, you can hardly make a statement. But three is a judgement, not a law. It stops the emptiest quotes, and no more than that. "In the morning" has three words too, and proves nothing.

The number has a name in the code, `MIN_EXCERPT_WORDS`, so you can find it and change it when real pages have taught us something.

## Go through the card, box by box

Now let's look at a whole card, and ask of each box: could the model have made this up, and what would happen if it did?

```text
name:         sourdough starter
other_names:  starter, levain
said_by:      Louis Pasteur
definition:   A mix of flour and water that has been left to ferment.
excerpt:      a mix of flour and water that has been left to ferment
```

The excerpt is real. It passed. But our baking page never mentions the word "levain", and it certainly never mentions Louis Pasteur.

**Who said it.** This is the most serious one. If it got through, your map would claim that a real person, by name, said something that they may never have said. The model may well "know" that Pasteur studied fermentation, but this page doesn't say that he defined a starter. So we look for the name on the page. If it isn't there, the box is emptied.

**Other names.** This looks harmless, but in part 3 it becomes powerful: an other name can join two concepts into one. If the model invents an other name, two ideas that have nothing to do with each other could be melted together. So each other name must be on the page as well. (A regular plural is enough: "starters" on the page counts for "starter".)

**The person's name,** on a card about a person. If the page says "Ana Brook" and the card says "Anna Brook", we'd be showing somebody who doesn't exist.

**The definition** can't be checked this way. It's supposed to be in other words. You saw this in lecture 04 (card C: a real sentence that doesn't support the claim), and it's still true. What we can do is keep the quote next to it, so that a reader can compare. That's why you decided to give the final map a place for the quote.

**The concept's name** isn't checked either, and that's a choice. We ask the model for the usual name in the singular. If the page only says "starters", then "starter" isn't on the page as a word, and we'd lose a good card because of an "s".

## Throw out the card, or only the box?

When something fails, we could always throw out the whole card. But think about the card above. The concept is right, and the definition has its proof. Only Pasteur is wrong. If we throw out everything, we lose something true because of a detail.

So the punishment fits the mistake:

| What fails | What goes | Why |
|---|---|---|
| The quote | The whole card | Nothing on the card has proof any more |
| A person's name | The whole card | Without the right name, there's nobody to show |
| An other name | Only that name | The concept stands without it |
| Who said it | Only that box | The concept stands without it |

Notice that we never *repair* anything. We don't guess that "Anna" must have been "Ana". We only remove what has no proof.

## Let's try it

Here is a complete example, with one page and two cards. The first few lines save the page, as `read` does in the real program:

```python
import tempfile
from pathlib import Path
from MindMap.pipeline.verify import verify
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import Extraction, FoundConcept, PageFindings

run_dir = Path(tempfile.mkdtemp())
(run_dir / "clean").mkdir()
(run_dir / "clean/baking.txt").write_text(
    "Bakers use a sourdough starter, a mix of flour and water[1] that has been left to ferment."
)

starter = FoundConcept(
    excerpt="a mix of flour and water that has been left to ferment",
    definition="A mix of flour and water that has been left to ferment.",
    name="sourdough starter",
    other_names=["starter", "levain"],
    said_by="Louis Pasteur",
)
resting = FoundConcept(
    excerpt="It takes about seven days to make a starter.",
    definition="The seven days a starter needs.",
    name="resting time",
    other_names=[],
    said_by=None,
)
source = Source(
    title="Baking", url="https://baking.example/", trust_tier=5, source_type=SourceType.ARTICLE
)
findings = PageFindings(concepts=[starter, resting], people=[], links=[])
extraction = Extraction(
    source=source, clean_file="clean/baking.txt", findings=findings, cost_usd=0.0
)

page = verify(extraction, run_dir, reason="practice")
for concept in page.findings.concepts:
    print("kept:", concept.name, concept.other_names, concept.said_by)
for item in page.rejected:
    print("rejected:", item.kind, "|", item.text, "|", item.problem)
```
```text
kept: sourdough starter ['starter'] None
rejected: other_name | levain | this name is not on the page
rejected: said_by | Louis Pasteur | this name is not on the page
rejected: concept | It takes about seven days to make a starter. | the quote is not on the page
```

The starter survives, without its two invented details. "Resting time" is gone. And each decision has a reason that you can read.

## Write down what you threw out

Those `rejected` lines aren't only for this example. They're saved with the page, and they go in the diary.

You might think that rejected cards are rubbish, and rubbish needn't be kept. But remember from lecture 04 that something *missing* is silent. If the map lacks an important idea, you'll want to know why. Did the model never find it? Or did it find it, and we threw it out over a comma? Those need different repairs. Only the record can tell you.

## Where this leaves us

After `verify`, every remaining card has a real quote of at least three words. Every person on a card, and every other name, is on the page. Everything that was removed is on record, with a reason.

**What is *not* solved.** Two problems go through:

- A real quote that doesn't support the definition. A person has to notice that. In section 07, the map will show the two side by side.
- A real name in the wrong place. Suppose that Ana Brook is on the page, but somebody else said the sentence. Our check only sees that her name is there.

Both leave a trail that a reader can follow. That's the honest limit of checking with plain code.

So each page is now as clean as we can make it, *by itself*. But we've read more than one page, and they talk about the same things.

**Next:** [Part 3, Which cards belong together?](3-which-cards-belong-together.md)
