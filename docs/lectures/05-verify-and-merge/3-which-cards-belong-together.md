# Part 3: Which cards belong together?

*Lecture 05 · [Overview](../05-verify-and-merge.md) · Previous: [Part 2](2-what-else-needs-proof.md) · Next: [Part 4, What does the joined concept keep?](4-what-we-keep.md)*

**The question for this part:** when are two names the same concept?

## Why it matters

Say that ten pages mention the sourdough starter. That gives us ten cards. If we put them on the map as they are, there'd be ten dots for one idea.

That's ugly, but it's worse than ugly. In section 06, a concept becomes important when many sources mention it. Ten dots with one source each all look unimportant. One dot with ten sources belongs in the middle. So if we don't join the cards, the most important idea of the field could end up at the edge.

Deciding which records are about the same real thing is called **entity resolution**. It's an old problem. Libraries have it with authors, and hospitals have it with patients.

## Two kinds of mistakes

There are two ways to get it wrong, and it helps to look at them before we choose any rules.

**Not joining what belongs together.** "Levain" and "sourdough starter" are two dots. The map is a bit cluttered. A reader who knows about bread will notice, and nothing on the map is false.

**Joining what doesn't belong together.** "Yeast" and "wild yeast" become one dot. Now the definition of packaged yeast from the shop stands under wild yeast. The map says something wrong, it has real quotes to back it up, and it's hard to spot.

The second mistake is much worse. So our rule will be careful: **join only when we have a reason that we can point to.** You chose two such reasons.

## Reason 1: it's the same name

"Sourdough starter", "sourdough-starter" and "Sourdough Starter" are clearly one name. So we bring each name into a simple form first, and compare those:

```python
from MindMap.pipeline.merge import name_key

for name in ["Sourdough Starter", "sourdough-starter", "  sourdough   starter", "wild yeast", "yeast"]:
    print(repr(name_key(name)))
```
```text
'sourdough starter'
'sourdough starter'
'sourdough starter'
'wild yeast'
'yeast'
```

The first three become the same, so those cards belong together. "Wild yeast" and "yeast" stay different, although one contains the other.

This is the same idea as in part 1: decide which differences don't matter, and remove them before comparing. The simple form is only for comparing. The map still shows the name as a page wrote it.

## Reason 2: a page says so

No amount of tidying turns "levain" into "sourdough starter". But the baking school's page says: "A levain, also called a sourdough starter". The model wrote that down in the box `other_names`, and in part 2 we checked that the name is really on the page.

That's a reason we can point to. It isn't our guess, and it isn't the model's general knowledge. So if one page gives a name as an other name, and another card has that as its main name, we join them.

Here are three pages. To keep the code short, the helper makes cards with only what matters here:

```python
from MindMap.pipeline.merge import Card, group_cards
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import FoundConcept

source = Source(title="A page", url="https://a.example/", trust_tier=5, source_type=SourceType.ARTICLE)

def card(name, *other_names):
    found = FoundConcept(
        excerpt="...", definition="...", name=name, other_names=list(other_names), said_by=None
    )
    return Card(found, source)

def show(*cards):
    print([[card.found.name for card in group] for group in group_cards(list(cards))])

show(card("sourdough starter"), card("levain"))
show(card("sourdough starter"), card("levain", "sourdough starter"))
show(card("sourdough starter", "levain"), card("levain", "leaven"), card("leaven"))
```
```text
[['sourdough starter'], ['levain']]
[['levain', 'sourdough starter']]
[['sourdough starter', 'levain', 'leaven']]
```

In the first line, nobody says that the two are the same, so there are two groups. In the second, one card says so, and there's one group.

The third line is interesting. No page says that a sourdough starter is a leaven. But one page connects starter and levain, and another connects levain and leaven. So all three belong together, in a chain. That's why the program doesn't look only once. After each join, it starts again and looks for the next one, until nothing changes.

## When a name fits twice

Now for the difficult case. Bakers sometimes call their starter "the mother". And people who make vinegar call their culture "the mother" too. Suppose that we've read a page about each, and a third page just talks about "mother":

```python
from MindMap.pipeline.merge import Card, find_users_of_aliases, group_cards
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import FoundConcept

source = Source(title="A page", url="https://a.example/", trust_tier=5, source_type=SourceType.ARTICLE)

def card(name, *other_names):
    found = FoundConcept(
        excerpt="...", definition="...", name=name, other_names=list(other_names), said_by=None
    )
    return Card(found, source)

groups = group_cards(
    [card("sourdough starter", "mother"), card("vinegar culture", "mother"), card("mother")]
)
print([group[0].found.name for group in groups])
for alias, users in find_users_of_aliases(groups).items():
    print(alias, "is used by", len(users), "concepts")
```
```text
['sourdough starter', 'vinegar culture', 'mother']
mother is used by 2 concepts
```

What would happen if we followed reason 2 without thinking? "Mother" would join the starter. "Mother" would also join the vinegar culture. And then, through the chain, the starter and the vinegar would be one concept. One ambiguous word would have melted two ideas together.

So there's an extra condition: **an other name joins two concepts only if exactly one concept uses it.** If two do, we can't tell which is meant. We join nothing, and note the name in the diary as unclear.

Then all three stay on the map as separate dots. That may be one too many, but nothing on the map is false. It's the milder mistake, and we made it on purpose.

There's a subtle point here. A name can look unclear at first and turn out to be clear. If starter and levain both use "leaven", that seems to be two concepts. But once those two have been joined, it's only one. Because the program looks again after each join, it gets this right, and the order in which you read the pages makes no difference.

## What we're missing

Suppose that one page says "sourdough starter", another says "natural leavening culture", and no page mentions both. We'll have two dots. Neither reason applies.

To find those, you'd have to compare *meanings*. There's a technique for that: a model turns each text into a long list of numbers, so that texts with similar meanings get similar numbers. That's called an **embedding**. You said that you want to use it later, and it's in `PLAN.md`.

It isn't in this version because it gives you a *degree* of similarity, not a reason. "These two are 87% alike" leaves the decision to you: is 87 enough? "Yeast" and "wild yeast" would score high as well. Before we use it, we want real maps, to see which duplicates are left and whether it would help.

## Where this leaves us

Cards are joined when their names match, or when a page says that one is another name for the other, and only one concept uses that name. Each join has a reason you can point to, and the diary lists them. When we aren't sure, we leave things apart.

**What is *not* solved.** Three things slip through: same meaning with no shared name, a plural next to a singular ("starters" and "starter"), and the rare case where two different ideas have exactly the same main name. The last one would be joined wrongly. It's unlikely within one topic, and you'd see it on the map as two definitions that have nothing to do with each other.

Now we have piles of cards. Each pile is about one idea. What do we make of a pile?

**Next:** [Part 4, What does the joined concept keep?](4-what-we-keep.md)
