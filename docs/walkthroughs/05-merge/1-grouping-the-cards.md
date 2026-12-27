# Part 1: Grouping the cards

*Walkthrough 05 · [Overview](../05-merge.md) · Next: [Part 2, Building the result](2-building-the-result.md)*

This part covers the first half of `merge.py`: the shapes, and the functions that decide which cards belong together.

## The beginning of the file

```python
"""Pipeline: merge (section 05). Combines the verified pages into one set of concepts. No model.

Spec: docs/lectures/05-verify-and-merge/5-putting-it-together.md. Tests: tests/test_merge.py.
"""
from dataclasses import dataclass
from pathlib import Path

from MindMap.pipeline.verify import VerifiedPage
from MindMap.schema import Claim, Concept, Definition, Link, Person, Source, StrictModel
from MindMap.tools.extract import FoundConcept
from MindMap.trace import write_trace_event
```

Most of these are the shapes from section 01. This is where the map's real concepts are made for the first time. Until now, we only had what the model wrote.

```python
class MergedFindings(StrictModel):
    """Everything the run found, with each concept and person listed once."""

    concepts: list[Concept]
    people: list[Person]
    links: list[Link]
```

This is what comes out, and what section 06 will build on.

```python
@dataclass
class Card:
    """One concept as one page describes it."""

    found: FoundConcept
    source: Source
```

A `Card` puts two things together: what the model found, and the page it came from. On a `VerifiedPage`, the source is written once for the whole page. As soon as we mix cards from different pages, each card must carry its own, or we'd lose track of who said what.

`@dataclass` is Python's own way to make a simple shape with named boxes.

- **Why not a Pydantic model here?** Pydantic checks data when it comes in from outside. A `Card` is only made and used inside this file, from two things that were checked already. There's nothing left to check.

```python
# All the cards that are about the same concept.
Group = list[Card]
```

This gives a second name to "a list of cards". It changes nothing for Python. But `list[Group]` is easier to read than `list[list[Card]]`.

## Comparing names

```python
def name_key(name: str) -> str:
    """Return the form in which names are compared: no capitals, hyphens or extra spaces."""
    return " ".join(name.casefold().replace("-", " ").split())
```

Read it from the inside out, with `"  Sourdough-Starter "` as the example:

1. `.casefold()` removes the capitals: `"  sourdough-starter "`
2. `.replace("-", " ")` turns the hyphen into a space: `"  sourdough starter "`
3. `.split()` cuts at spaces, however many there are: `["sourdough", "starter"]`
4. `" ".join(...)` puts the words together with one space between: `"sourdough starter"`

I call the result a *key*, because it's used to look things up. It's never shown to a reader.

```python
def main_names(group: Group) -> set[str]:
    return {name_key(card.found.name) for card in group}
```

All main names in a group, as keys. The curly brackets make a **set**: a collection in which everything appears only once. A group begins with one main name, and gets more when groups are joined.

## Who uses which other name?

```python
def find_users_of_aliases(groups: list[Group]) -> dict[str, list[Group]]:
    """For each other name, list the groups that use it (not as their own main name)."""
    users: dict[str, list[Group]] = {}
    for group in groups:
        aliases = {name_key(other) for card in group for other in card.found.other_names}
        # Sorted, because the order of a set can differ from run to run.
        for alias in sorted(aliases - main_names(group)):
            users.setdefault(alias, []).append(group)
    return users
```

An other name is also called an **alias**. This function makes a list for each alias: which groups use it?

For each group, we collect all other names. Then `aliases - main_names(group)` takes away the names that the group already has as main names. With sets, `-` means "without". That matters after joining. Once "levain" and "sourdough starter" are one group, "levain" isn't a pointer to somewhere else any more. It's already home.

`users.setdefault(alias, [])` means: give me the list for this alias, and if there's none yet, start an empty one. Then we add the group to it.

- **Why `sorted`?** Sets have no fixed order. Python may go through the same set in a different order the next time you start it. The diary would then list names in a different order on each run, although nothing had changed. Sorting prevents that.

## Finding two groups to join

```python
def find_pair_to_join(groups: list[Group]) -> tuple[Group, Group] | None:
    """Find a group whose main name is an other name of exactly one other group."""
    group_called = {name: group for group in groups for name in main_names(group)}
    for alias, users in find_users_of_aliases(groups).items():
        if alias in group_called and len(users) == 1:
            return users[0], group_called[alias]
    return None
```

First we make a lookup table: from each main name to its group. Then we go through the aliases. We're looking for one that passes two tests:

- `alias in group_called`: some group has this alias as its *main* name. So there's something to join.
- `len(users) == 1`: only one group uses the alias. So it's clear what is meant.

If both are true, we return the two groups. The second test is the "mother" rule from the lecture. If you removed it, the first group that says "mother" would grab that card.

If nothing passes, the answer is `None`: we're done.

## Grouping

```python
def group_cards(cards: list[Card]) -> list[Group]:
    """Put the cards about the same concept together, by main name and stated other names."""
    by_name: dict[str, Group] = {}
    for card in cards:
        by_name.setdefault(name_key(card.found.name), []).append(card)
    groups = list(by_name.values())

    # Joining two groups can make another pair clear, so look again after each one.
    while (pair := find_pair_to_join(groups)) is not None:
        keep, absorb = pair
        keep.extend(absorb)
        groups.remove(absorb)
    return groups
```

This is reason 1 and reason 2 from the lecture, one after the other.

**The first half** puts cards with the same name together. After it, each name has exactly one group.

**The second half** joins groups, one pair at a time. `:=` is a shortcut that stores a value and uses it at once. So the line says: "find a pair, call it `pair`, and as long as there is one, do this."

Then `keep` gets all the cards of `absorb`, and `absorb` is taken off the list. After that, the search starts again from the beginning, with one group fewer.

- **Will it ever stop?** Yes. Each round removes one group, and you can't remove more than there are.
- **Why start again each time?** Because joining can make other things clear. If two groups both use "leaven", it's unclear. If those two are joined, only one group uses it.
- **The alternative I rejected** is to go through the aliases once and join whatever fits. That's faster. But then the result would depend on the order of the pages, and that's hard to explain to anybody.

## Watch it happen

```python
from MindMap.pipeline.merge import Card, find_pair_to_join, main_names
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import FoundConcept

source = Source(title="A page", url="https://a.example/", trust_tier=5, source_type=SourceType.ARTICLE)

def group(name, *other_names):
    found = FoundConcept(
        excerpt="...", definition="...", name=name, other_names=list(other_names), said_by=None
    )
    return [Card(found, source)]

groups = [group("sourdough starter", "levain", "leaven"), group("levain", "leaven"), group("leaven")]
while (pair := find_pair_to_join(groups)) is not None:
    keep, absorb = pair
    print("join", sorted(main_names(keep)), "and", sorted(main_names(absorb)))
    keep.extend(absorb)
    groups.remove(absorb)
print("groups left:", len(groups))
```
```text
join ['sourdough starter'] and ['levain']
join ['levain', 'sourdough starter'] and ['leaven']
groups left: 1
```

At first, "leaven" is used by two groups, so it's skipped. "Levain" is clear, so that's joined first. In the second round, only one group uses "leaven", and it can be joined as well.

**Something to change:** remove `"levain"` from the first group, and say what you expect before you run it.

<details><summary>What happens</summary>

Nothing is joined, and three groups are left. "Leaven" is used by two groups, and nothing says that those two are the same.

</details>

## Where this leaves us

We have groups, and each group is about one idea. But a group is still just a list of cards.

**Next:** [Part 2, Building the result](2-building-the-result.md)
