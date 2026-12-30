# Part 2: Checking a page

*Walkthrough 15 · [Overview](0-overview.md) · Previous: [Part 1](1-finding-a-quote.md)*

`verify` goes through all the cards of one page, and uses `find_on_page` from part 1 to decide what may stay.

## The beginning

```python
def verify(extraction: Extraction, run_dir: Path, *, reason: str) -> VerifiedPage:
    """Check one page's findings against its saved text; save and trace the result.

    Drops an item whose excerpt is not on the page. Each excerpt that passes is replaced
    by the page's own words.
    """
    page_text = (run_dir / extraction.clean_file).read_text(encoding="utf-8")
    rejected: list[Rejected] = []
```

The page's text isn't passed in. `verify` opens the file itself, in the run folder. That's deliberate. We promise that every quote is in the *saved* page, so that's what we compare with. If the text came from somewhere else, the two might differ, and nobody would know.

`rejected` starts empty, and fills up along the way.

## Two small helpers

```python
    def reject(kind: str, name: str, text: str, problem: str) -> None:
        rejected.append(Rejected(kind=kind, name=name, text=text, problem=problem))
```

This is only a shorter way to add something to the list. It's a function inside a function, so it can reach `rejected` directly.

```python
    def check_excerpt(kind: str, name: str, excerpt: str) -> str | None:
        words = [piece for piece, _, _ in split_into_pieces(excerpt) if piece[0].isalnum()]
        if len(words) < MIN_EXCERPT_WORDS:
            reject(kind, name, excerpt, "the quote is too short to prove anything")
            return None
        found = find_on_page(excerpt, page_text)
        if found is None:
            reject(kind, name, excerpt, "the quote is not on the page")
        return found
```

This one is used for all three kinds of cards. It gives back the page's own words, or `None` if the card has to go.

First it counts words. A comma is a piece too, but it isn't a word, so we only count pieces that begin with a letter or a digit. That's what `piece[0].isalnum()` asks. Then it looks for the quote.

Notice that both ways to fail write down their own reason. When you read the diary, "too short" and "not on the page" tell you different things about what the model did.

## Concepts

```python
    # 1. Concepts. Other names and the speaker must be on the page too, but a wrong one
    # only costs that detail, not the whole concept.
    concepts = []
    for concept in extraction.findings.concepts:
        excerpt = check_excerpt("concept", concept.name, concept.excerpt)
        if excerpt is None:
            continue
        other_names = []
        for other_name in concept.other_names:
            if other_name_is_on_page(other_name, page_text):
                other_names.append(other_name)
            else:
                reject("other_name", concept.name, other_name, "this name is not on the page")
        said_by = concept.said_by
        if said_by is not None and find_on_page(said_by, page_text) is None:
            reject("said_by", concept.name, said_by, "this name is not on the page")
            said_by = None
        checked = {"excerpt": excerpt, "other_names": other_names, "said_by": said_by}
        concepts.append(concept.model_copy(update=checked))
```

If there's no proof, `continue` jumps to the next card. Nothing below it happens for this one.

Then come the two details that may be removed without losing the card. Each other name is looked up, in the singular or the plural, and only those on the page go into the new list. The speaker is looked up too, and replaced by `None` if they aren't there. In the schema, `None` for `said_by` honestly means "we don't know".

We don't use the three-word rule here. A name such as "levain" has only one word, and that's normal for a name.

The last two lines make the checked card. `model_copy(update=...)` makes a copy with some boxes replaced.

- **Why a copy?** If we changed the original card, then the `extraction` that somebody handed to us would quietly change too. They might still need it as it was.
- **A trap:** `model_copy` doesn't check the new values against the rules of the form. It trusts you. Here that's safe. The excerpt is a piece of the page with at least three words, and the names come from a card that was already checked.

## People

```python
    # 2. People. Without the right name there is nobody to show, so the name must be there.
    people = []
    for person in extraction.findings.people:
        excerpt = check_excerpt("person", person.name, person.excerpt)
        if excerpt is None:
            continue
        if find_on_page(person.name, page_text) is None:
            reject("person", person.name, person.name, "this name is not on the page")
            continue
        people.append(person.model_copy(update={"excerpt": excerpt}))
```

Nearly the same, with one difference: if the name isn't on the page, the whole card goes. Look at `continue` after the second `reject`.

In the diary, both kinds of failure have `person` as their kind. The `problem` tells you whether it was the quote or the name.

## Links

```python
    # 3. Links. Whether both ends exist is for merge: another page may define them.
    links = []
    for link in extraction.findings.links:
        name = f"{link.from_concept} -> {link.to_concept}"
        excerpt = check_excerpt("link", name, link.excerpt)
        if excerpt is not None:
            links.append(link.model_copy(update={"excerpt": excerpt}))
```

A link has no name of its own, so we make one from its two ends, such as `wild yeast -> sourdough starter`. It's only used if the link is rejected.

The comment tells you what we don't check here. The concept at the other end might be on a page that we haven't seen. Only `merge` sees all of them.

## Save, then write it down

```python
    # 4. Save, then trace. What was rejected goes in the diary in full.
    result = VerifiedPage(
        source=extraction.source,
        clean_file=extraction.clean_file,
        findings=PageFindings(concepts=concepts, people=people, links=links),
        rejected=rejected,
    )
    verified_file = f"verified/{Path(extraction.clean_file).stem}.json"
    (run_dir / verified_file).parent.mkdir(parents=True, exist_ok=True)
    (run_dir / verified_file).write_text(result.model_dump_json(indent=2), encoding="utf-8")
    write_trace_event(
        run_dir,
        step="verify",
        decided_by="code",
        decision="checked the findings against the page",
        reason=reason,
        inputs={"clean_file": extraction.clean_file},
        outputs={
            "verified_file": verified_file,
            "concepts": len(concepts),
            "people": len(people),
            "links": len(links),
            "rejected": [item.model_dump() for item in rejected],
        },
    )
    return result
```

You know this pattern from `extract`: make the result, save it, then write in the diary that it's saved. `.stem` is the file's name without its folder and ending, so all files of one page share a name.

The full list of rejected things goes in the diary, not only the number. **The alternative I rejected** is to write just "3 rejected". That would be shorter. But then the question "why isn't this idea on my map?" would send you looking through other files.

**What isn't here:** there's no `raise`. If all cards are rejected, you get an empty result, and that's a proper answer. The only thing that stops `verify` is a missing text file, and then Python's own error says which file it was.

## Run it yourself

The complete example in [part 2 of the lecture](../../lectures/05-verify-and-merge/2-what-else-needs-proof.md) runs `verify` on a page with two cards. Paste it into Python, then try these changes. Say what you expect before you run each one:

1. Change the quote of `resting` to `"to ferment"`. Which reason will you see?
2. Change `said_by` to `"Bakers"`. Is it kept? Should it be?
3. Add the word `levain` somewhere in the page's text. What changes?

<details><summary>What happens</summary>

1. "the quote is too short to prove anything". It *is* on the page, but it has only two words.
2. It's kept, because the word is on the page. It isn't a sensible speaker, but plain code can't know that.
3. `levain` stays as an other name. The program only checks that the word is there, not that the page says what it means.

</details>

## Where this leaves us

Each page now has a `VerifiedPage`, on disk and in memory. Every quote in it is the page's own text. Everything that was removed is on record.

**Can you explain it?**

- Why does `verify` read the text from the disk?
- Why does a wrong speaker cost only one box, and a wrong person's name the whole card?
- Why do we copy a card, and not change it?
- What can still be wrong on a card that passed?

**Next:** [the walkthrough of merge](../16-merge/0-overview.md)
