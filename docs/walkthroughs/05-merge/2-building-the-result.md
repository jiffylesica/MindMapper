# Part 2: Building the result

*Walkthrough 05 · [Overview](../05-merge.md) · Previous: [Part 1](1-grouping-the-cards.md)*

Now each group becomes a concept, and the people and links are added.

## Removing exact repeats

```python
def without_repeats(items: list) -> list:
    """Keep the first of each set of equal items, in order."""
    kept = []
    for item in items:
        if item not in kept:
            kept.append(item)
    return kept
```

It goes through the items, and keeps one only if it isn't in the new list yet.

- **Why not a set?** A set would remove repeats in one word. But it loses the order, and we want the most trusted definition to stay first. Also, our Pydantic models can't be put in a set.

## From a group to a concept

```python
def build_concept(group: Group) -> Concept:
    """Turn a group of cards into one concept that keeps every definition."""
    # Most trusted source first. Sorting keeps the page order among equals.
    cards = sorted(group, key=lambda card: card.source.trust_tier)

    # The name that most cards use. max returns the first of several equals, so the
    # most trusted source decides a tie.
    used = [name_key(card.found.name) for card in cards]
    name = max(cards, key=lambda card: used.count(name_key(card.found.name))).found.name
```

**Sorting.** `sorted` puts the cards in the order of the trust tier, and 1 is the most trusted. When two cards have the same tier, they stay in the order they had. Python promises that.

**Choosing the name.** `used` is the list of all main names, as keys. For each card, we count how often its name is in there. `max` picks the card with the highest count, and `.found.name` is the name as the page wrote it.

If two are equally common, `max` takes the first one it meets. We've just sorted by trust, so that's the one from the more trusted source. The comment says so, because otherwise it would look like luck.

```python
    other_names: dict[str, str] = {}
    for card in cards:
        for other in [card.found.name, *card.found.other_names]:
            if name_key(other) != name_key(name):
                other_names.setdefault(name_key(other), other)
```

This collects all the names that didn't become the title. For each card, we look at its main name and its other names together. The `*` unpacks a list into the new one.

It's a dictionary, from key to name, so that "Levain" and "levain" count as one. `setdefault` keeps the first spelling. The `if` leaves out the title itself.

```python
    definitions = [
        Definition(
            text=card.found.definition,
            excerpt=card.found.excerpt,
            source_url=card.source.url,
            said_by=card.found.said_by,
            trust_tier=card.source.trust_tier,
        )
        for card in cards
    ]
    return Concept(
        name=name,
        other_names=list(other_names.values()),
        definitions=without_repeats(definitions),
    )
```

Each card becomes a `Definition` with its proof. Look at where each box comes from. The text, the quote and the speaker come from the card. The address and the trust tier come from the source. Nothing is invented here, and nothing is reworded.

`said_on` isn't filled in. We may know the date of a page, but not the date on which somebody said a sentence. The box stays empty, which is honest.

`contested` and `ring` aren't mentioned either, so they keep their defaults: `False` and `None`.

- **A trap for later:** `False` here means "nobody has judged this". It doesn't mean "all sources agree".

## People

```python
def merge_people(pages: list[VerifiedPage]) -> list[Person]:
    """List each person once, with every reason why they matter. Compares names only."""
    names: dict[str, str] = {}
    reasons: dict[str, list[Claim]] = {}
    for page in pages:
        for person in page.findings.people:
            key = name_key(person.name)
            names.setdefault(key, person.name)
            claim = Claim(
                statement=person.why_they_matter,
                source_url=page.source.url,
                excerpt=person.excerpt,
            )
            reasons.setdefault(key, []).append(claim)
    return [
        Person(name=names[key], why_they_matter=without_repeats(reasons[key])) for key in names
    ]
```

There are two dictionaries with the same keys. `names` remembers how the name was written the first time. `reasons` collects why the person matters. Each reason is a `Claim`, with its statement, address and quote.

People are compared by `name_key`, and by nothing else. There's no box for a person's other names, and we don't guess.

## Where does a name lead now?

```python
def names_that_lead_to(groups: list[Group], concepts: list[Concept]) -> dict[str, str]:
    """For each name that is clear, give the name of the concept it leads to.

    Main names always count. An other name counts only if a single concept uses it.
    """
    leads_to = {}
    for group, concept in zip(groups, concepts, strict=True):
        for name in main_names(group):
            leads_to[name] = concept.name
    for alias, users in find_users_of_aliases(groups).items():
        if len(users) == 1:
            leads_to[alias] = leads_to[name_key(users[0][0].found.name)]
    return leads_to
```

This makes a lookup table, from a name to the title of a concept.

**The first loop** handles main names. `zip` walks through two lists side by side: the first group with the first concept, and so on. `strict=True` makes it stop with an error if the lists aren't equally long, so they can never get out of step without anyone noticing.

If a group was joined from "levain" and "sourdough starter", both names now lead to the same title.

**The second loop** adds other names, but only those that a single group uses. `users[0][0].found.name` looks complicated: the first group that uses it, the first card in that group, the name on that card. We look that name up in the table that we've just filled.

## Links

```python
def merge_links(
    pages: list[VerifiedPage], leads_to: dict[str, str]
) -> tuple[list[Link], list[dict[str, str]]]:
    """Point the links at the merged concepts. Returns the links, and those left out.

    The same link from two pages stays twice, because each has its own proof.
    """
    links = []
    dropped = []
    for page in pages:
        for found in page.findings.links:
            from_concept = leads_to.get(name_key(found.from_concept))
            to_concept = leads_to.get(name_key(found.to_concept))
            if from_concept is None or to_concept is None:
                problem = "one of its ends does not lead to one clear concept"
            elif from_concept == to_concept:
                problem = "both ends are the same concept"
            else:
                problem = None

            if problem is not None:
                ends = f"{found.from_concept} -> {found.to_concept}"
                dropped.append({"link": ends, "source_url": page.source.url, "problem": problem})
                continue
            claim = Claim(
                statement=found.statement, source_url=page.source.url, excerpt=found.excerpt
            )
            links.append(
                Link(
                    from_concept=from_concept,
                    to_concept=to_concept,
                    link_type=found.link_type,
                    claim=claim,
                )
            )
    return without_repeats(links), dropped
```

For each link, we look up both ends. `.get` gives `None` if the name isn't in the table.

Then we decide what's wrong, if anything. The order matters: if both ends lead nowhere, they're both `None`, and so they're "equal". If we asked first whether they're the same, we'd write down the wrong reason.

If there's a problem, we note the link with its reason, and `continue` with the next. Otherwise, we make a proper `Link` with the *new* names and the *old* proof.

The function gives back two things: the links, and what was left out. The second goes in the diary.

- **The alternative I rejected** is to let the schema notice a link to itself. It would, with a `ValidationError`. But then one empty link would stop the whole merge. It isn't a fault in the program. It's something that naturally happens when you join concepts.

## The whole thing

```python
def merge(pages: list[VerifiedPage], run_dir: Path, *, reason: str) -> MergedFindings:
    """Combine the verified pages into one entry per concept and person; save and trace it.

    Keeps every definition and never sets `contested`. Drops a link if an end does not
    lead to one clear concept, or if both ends are the same concept.
    """
    # 1. Concepts: group the cards of all pages, then build one concept from each group.
    cards = [Card(found, page.source) for page in pages for found in page.findings.concepts]
    groups = group_cards(cards)
    concepts = [build_concept(group) for group in groups]

    # 2. People and links.
    people = merge_people(pages)
    links, dropped_links = merge_links(pages, names_that_lead_to(groups, concepts))

    # 3. Save, then trace. The diary says which names were joined, and what was left out.
    result = MergedFindings(concepts=concepts, people=people, links=links)
    merged_file = "merged.json"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / merged_file).write_text(result.model_dump_json(indent=2), encoding="utf-8")
    joined_names = [sorted(main_names(group)) for group in groups if len(main_names(group)) > 1]
    unclear_names = [
        alias for alias, users in find_users_of_aliases(groups).items() if len(users) > 1
    ]
    write_trace_event(
        run_dir,
        step="merge",
        decided_by="code",
        decision="combined the pages",
        reason=reason,
        inputs={"clean_files": [page.clean_file for page in pages]},
        outputs={
            "merged_file": merged_file,
            "concepts": len(concepts),
            "people": len(people),
            "links": len(links),
            "joined_names": joined_names,
            "unclear_names": unclear_names,
            "dropped_links": dropped_links,
        },
    )
    return result
```

Thanks to the small functions, this reads almost like the description in the lecture: concepts, then people and links, then save and write it down.

The diary line has three lists that are worth knowing. `joined_names` shows what was put together. `unclear_names` shows which other names fitted more than one concept. `dropped_links` shows the links that were left out, with the reason. If something on the map surprises you, start there.

**One thing to know about `merged.json`:** there's one for each run, and running `merge` again replaces it. Nothing is lost, because it can always be made again from the files in `verified/`.

## Run it yourself

[Part 4 of the lecture](../../lectures/05-verify-and-merge/4-what-we-keep.md) has a complete example with two pages. Paste it into Python, then try these changes, and say first what you expect:

1. Give both pages the trust tier 5. What is the title now?
2. Remove `"sourdough starter"` from the school's card. How many concepts are there, and where does the link go?
3. Change the end of the link from `starter` to `oven`.

<details><summary>What happens</summary>

1. The title is still `levain`, but for a different reason. Both names are used once and both tiers are equal, so the first card in the group decides. The levain card comes first, because the group that states the other name is the one that stays.
2. Three. Nothing connects the two any more. The link goes to `sourdough starter`, because "starter" is an other name of that one.
3. There are no links. The diary says that one of its ends does not lead to one clear concept.

</details>

## Where this leaves us

There's one file, `merged.json`, with everything the run found. Each concept is there once, with all its definitions and their proof. But it's a list, not a map yet. Nothing says which concepts matter most. That's section 06.

**Can you explain it?**

- Why must the concepts be finished before the links can be done?
- Why does the search for pairs start again after each join?
- How can a link disappear, although its quote was fine?
- Where would you look to find out why two ideas became one?
