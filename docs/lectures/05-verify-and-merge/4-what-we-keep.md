# Part 4: What does the joined concept keep?

*Lecture 05 · [Overview](../05-verify-and-merge.md) · Previous: [Part 3](3-which-cards-belong-together.md) · Next: [Part 5, Putting it together](5-putting-it-together.md)*

**The question for this part:** what happens to the definitions, the people and the links when cards are joined?

## Two definitions, one idea

We have a pile with two cards in it. One page says that a starter is "a mix of flour and water that has been left to ferment". The other says that a levain is "a living culture of wild yeast and bacteria".

There are three things we could do.

We could **pick the best one.** But which is best? The first tells you what goes in, and the second tells you what's alive in it. If you pick one, you lose something, and nobody will ever know that it was there.

We could **blend them into one** new sentence. That would read nicely. But who said that sentence? Nobody. It has no source, so it breaks our most important promise.

Or we can **keep them all**, side by side, each with its own quote and address. That's what we do. The map becomes a bit fuller, and stays honest. A newcomer sees that there's more than one way to explain an idea, which is often how you come to understand it.

The definitions are sorted by trust: the source with the lowest trust tier (the most trusted) comes first. So if a reader looks at only one, it's the one we trust most.

The only thing we remove is an exact repeat: the same words, with the same quote, from the same address. That tells you nothing new.

## Do they disagree?

Your original idea for the map says that a concept is **contested** when experts define it differently. The schema has a box for it. Should `merge` tick that box when there's more than one definition?

Look at our two definitions. The words are almost completely different. But there's no disagreement. Both can be true at once.

Now take these two: "A starter must be fed every day" and "A starter needs feeding once a week". They share most of their words, and they contradict each other.

So the number of shared words tells you nothing about agreement. In these examples it even points the wrong way. To see a disagreement, you have to understand the sentences. Plain code can't do that.

You decided that we don't guess in this version. `contested` always stays `False`. That's honest as long as we remember what it means here: *nobody has judged this*. It doesn't mean that all sources agree. When we build the viewer in section 07, it mustn't say anything like "undisputed".

## Which name goes on the map?

A pile can hold several names. Only one can be the title, and the others go in `other_names`.

We take the name that **most cards** use. If two are equally common, the more trusted source decides. The idea is simple: a newcomer will meet the common name most often, so that's the one to learn first.

## People

With people, we're even more careful. We join them only if the name is the same, apart from capitals, hyphens and spaces. "Ana Brook" and "A. Brook" stay two people. They may be one person, but they may also be Ana and her brother Adam. Mixing up two real people is a worse mistake than listing one twice.

A person can matter for more than one reason. So each reason is kept, with its own quote and address, just like the definitions.

## Links have to follow

Here's something that's easy to forget. Links use names. The baking page says: "wild yeast" is part of "starter". But after joining, there may be no concept called "starter" any more. It's now an other name of "levain". The link would point to nothing.

So each end of a link has to be looked up: which concept does this name lead to *now*? Main names always lead somewhere. Other names do too, as long as only one concept uses them. That's the same rule as in part 3.

```mermaid
flowchart TD
    l["wild yeast<br/>is part of<br/>starter"]:::input --> q1{"Does each end lead<br/>to one clear concept?"}:::work
    q1 -->|no| d["Left out, and<br/>written in the diary"]:::bad
    q1 -->|yes| q2{"Are they two<br/>different concepts?"}:::work
    q2 -->|no| d
    q2 -->|yes| ok["wild yeast<br/>is part of<br/>levain"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Two things can go wrong, as the chart shows.

**An end leads nowhere.** Perhaps the model linked "wild yeast" to "oven" but never made a card for "oven". Or it did, and `verify` threw it out. We could create an "oven" on the spot. But then there'd be a concept on the map without a definition or a source. So the link goes.

**Both ends lead to the same concept.** A page may say that "a levain is a kind of sourdough starter". After joining, that says that a levain is a kind of levain. It was a sensible sentence once, but now it's empty, and the schema wouldn't accept it anyway.

This is also why `verify` left the ends alone in part 2. It sees only one page. The concept at the other end may be on a different page, so only `merge` can judge.

**If two pages state the same link, we keep it twice.** Each one has its own quote, and that's evidence. In section 06, the graph will draw one line with two proofs behind it.

## Seeing it work

Here are two pages that already went through `verify`:

```python
import tempfile
from pathlib import Path
from MindMap.pipeline.merge import merge
from MindMap.pipeline.verify import VerifiedPage
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import FoundConcept, FoundLink, PageFindings

def card(name, definition, excerpt, *other_names):
    return FoundConcept(
        excerpt=excerpt, definition=definition, name=name, other_names=list(other_names), said_by=None
    )

def page(site, trust_tier, concepts, links):
    source = Source(
        title=site, url=f"https://{site}.example/", trust_tier=trust_tier, source_type=SourceType.ARTICLE
    )
    findings = PageFindings(concepts=concepts, people=[], links=links)
    return VerifiedPage(source=source, clean_file=f"clean/{site}.txt", findings=findings, rejected=[])

sentence = "The wild yeast in the starter makes the dough rise."
baking = page(
    "baking",
    5,
    [
        card("sourdough starter", "A mix of flour and water that has been left to ferment.",
             "a mix of flour and water[1] that has been left to ferment", "starter"),
        card("wild yeast", "Yeast that makes the dough rise.", sentence),
    ],
    [FoundLink(excerpt=sentence, statement="Wild yeast is part of a starter.",
               from_concept="wild yeast", to_concept="starter", link_type="is_part_of")],
)
school = page(
    "school",
    3,
    [card("levain", "A living culture of wild yeast and bacteria.",
          "is a living culture of wild yeast and bacteria", "sourdough starter")],
    [],
)

result = merge([baking, school], Path(tempfile.mkdtemp()), reason="practice")
for concept in result.concepts:
    print(concept.name, "| also:", concept.other_names)
    for definition in concept.definitions:
        print("   ", definition.text, "|", definition.source_url)
for link in result.links:
    print(link.from_concept, "|", link.link_type.value, "|", link.to_concept)
```
```text
wild yeast | also: []
    Yeast that makes the dough rise. | https://baking.example/
levain | also: ['sourdough starter', 'starter']
    A living culture of wild yeast and bacteria. | https://school.example/
    A mix of flour and water that has been left to ferment. | https://baking.example/
wild yeast | is_part_of | levain
```

Three cards became two concepts. The levain has both definitions, and the school comes first, because its trust tier is 3 and the baking site's is 5. The two names were equally common, so the school's name won.

And look at the last line. The baking page never mentions a levain. It said "starter". The link followed.

## Where this leaves us

A joined concept keeps every definition with its proof, the best trusted first. It has the most common name as its title. People are joined only by name. Links are moved to the joined concepts, or left out with a reason.

**What is *not* solved.** We don't know whether definitions contradict each other. And the map has no order yet. Every concept is just an item in a list, and nothing says which of them matter. That's for section 06.

**Next:** [Part 5, Putting it together](5-putting-it-together.md)
