# Part 2: The tests for merge

*Walkthrough 05 · [Overview](../05-verify-merge-tests.md) · Previous: [Part 1](1-verify-tests.md)*

## What all the tests share

```python
"""Acceptance tests for section 05, second half: merge. No model, no network."""
import json
from itertools import permutations

import pytest

from MindMap.pipeline.merge import MergedFindings, merge
from MindMap.pipeline.verify import VerifiedPage
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import PageFindings
```

`permutations` gives you all possible orders of a list. You'll see what it's for in a moment.

```python
def concept(name, other_names=(), definition="What it is.", said_by=None):
    return {
        "excerpt": f"a sentence about {name}",
        "definition": definition,
        "name": name,
        "other_names": list(other_names),
        "said_by": said_by,
    }
```

```python
def person(name, why="Wrote about bread."):
    return {"excerpt": f"a sentence about {name}", "why_they_matter": why, "name": name}
```

```python
def link(start, finish, link_type="is_part_of"):
    return {
        "excerpt": f"a sentence about {start} and {finish}",
        "statement": f"{start} belongs to {finish}.",
        "from_concept": start,
        "to_concept": finish,
        "link_type": link_type,
    }
```

Three small helpers that make cards. A test should show only what matters for it. If a test is about names, you don't want to read a whole card each time. The quotes here are only fillers. `merge` never looks at whether they're real, because that was the job of `verify`.

```python
def page(site, concepts=(), people=(), links=(), trust_tier=5):
    return VerifiedPage(
        source=Source(
            title=site,
            url=f"https://{site}.example/",
            trust_tier=trust_tier,
            source_type=SourceType.ARTICLE,
        ),
        clean_file=f"clean/{site}.txt",
        findings=PageFindings.model_validate(
            {"concepts": list(concepts), "people": list(people), "links": list(links)}
        ),
        rejected=[],
    )
```

This makes a `VerifiedPage` from a short name. `page("a", ...)` gets the address `https://a.example/`.

```python
def combine(run_dir, *pages):
    return merge(list(pages), run_dir, reason="learn about bread")


def names(result):
    return [item.name for item in result.concepts]


def last_event(run_dir):
    return json.loads((run_dir / "trace.jsonl").read_text().splitlines()[-1])
```

`combine` runs `merge`. `names` lists the titles of the concepts. `last_event` reads the newest line of the diary.

## Group 1: which cards belong together?

### Small differences in a name

```python
# Group 1: which cards are about the same concept?


@pytest.mark.parametrize("name", ["Sourdough Starter", "sourdough-starter", " sourdough  starter"])
def test_small_differences_in_a_name_do_not_matter(tmp_path, name):
    result = combine(
        tmp_path, page("a", [concept("sourdough starter")]), page("b", [concept(name)])
    )
    assert names(result) == ["sourdough starter"]
```

Capitals, a hyphen, and extra spaces. **What could go wrong:** one idea shows up as several dots. **If it fails,** you see them both. Without the rule for hyphens:

```text
AssertionError: assert ['sourdough s...ough-starter'] == ['sourdough starter']
  Left contains one more item: 'sourdough-starter'
```

### Different names stay apart

```python
def test_different_names_stay_apart(tmp_path):
    result = combine(tmp_path, page("a", [concept("yeast")]), page("b", [concept("wild yeast")]))
    assert names(result) == ["yeast", "wild yeast"]
```

The other side. "Yeast" is contained in "wild yeast", and still they're two ideas. **What could go wrong:** the packet from the shop is described under wild yeast.

### A stated other name joins two

```python
@pytest.mark.parametrize("order", [1, -1], ids=["alias first", "alias last"])
def test_stated_other_name_joins_two_concepts(tmp_path, order):
    pages = [page("a", [concept("sourdough starter", ["levain"])]), page("b", [concept("levain")])]
    result = combine(tmp_path, *pages[::order])
    assert len(result.concepts) == 1
    assert last_event(tmp_path)["outputs"]["joined_names"] == [["levain", "sourdough starter"]]
```

One page says that a starter is also called levain. The other page only knows "levain". They must become one, and the diary must say so.

It runs twice, with the pages in both orders. `pages[::1]` is the list as it is, and `pages[::-1]` is the list backwards.

### A chain

```python
def test_a_chain_of_other_names_is_joined(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["levain"])]),
        page("b", [concept("levain", ["leaven"])]),
        page("c", [concept("leaven")]),
    )
    assert len(result.concepts) == 1
```

Starter is connected to levain, and levain to leaven. All three are one. **If it fails,** the program has stopped looking too early:

```text
AssertionError: assert 2 == 1
```

### An other name that fits two

```python
def test_other_name_that_fits_two_concepts_joins_nothing(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["mother"])]),
        page("b", [concept("vinegar culture", ["mother"])]),
        page("c", [concept("mother")]),
    )
    assert names(result) == ["sourdough starter", "vinegar culture", "mother"]
    assert last_event(tmp_path)["outputs"]["unclear_names"] == ["mother"]
```

```python
def test_two_concepts_that_only_share_an_other_name_stay_apart(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["mother"])]),
        page("b", [concept("vinegar culture", ["mother"])]),
    )
    assert names(result) == ["sourdough starter", "vinegar culture"]
```

These two are about "mother", which can mean a sourdough starter or a vinegar culture. In the first, there's also a card called "mother". In the second, there isn't. In both, nothing may be joined.

**What could go wrong:** this is the worst mistake that `merge` can make. One word with two meanings melts two ideas together. **If it fails,** you can see it happen. Three ideas went in, and one came out:

```text
AssertionError: assert ['vinegar culture'] == ['sourdough s...re', 'mother']
```

### Unclear at first, clear later

```python
def test_other_name_can_become_clear_after_joining(tmp_path):
    # "leaven" seems to fit two concepts, until those two turn out to be one.
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["levain", "leaven"])]),
        page("b", [concept("levain", ["leaven"])]),
        page("c", [concept("leaven")]),
    )
    assert len(result.concepts) == 1
```

"Leaven" is used by two concepts, so it seems unclear. But those two are the same, and once they're joined, it's clear. This fails if the program looks only once.

### The order doesn't matter

```python
def test_order_of_the_pages_does_not_change_what_is_joined(tmp_path):
    pages = [
        page("a", [concept("sourdough starter", ["levain", "mother"])]),
        page("b", [concept("levain")]),
        page("c", [concept("vinegar culture", ["mother"])]),
        page("d", [concept("mother")]),
    ]
    for number, order in enumerate(permutations(pages)):
        run_dir = tmp_path / str(number)
        combine(run_dir, *order)
        joined = last_event(run_dir)["outputs"]["joined_names"]
        assert joined == [["levain", "sourdough starter"]]
```

Four pages can be read in 24 different orders. The test tries them all, and the same things must be joined each time.

**What could go wrong:** the program visits the same pages in a different order one day, and your map has different concepts. You'd never find out why. I didn't have to think about which orders are dangerous. The computer tries every one.

This test only looks at *what* is joined. The order in which concepts are listed can differ, and that's fine, because section 06 will sort them by importance.

## Group 2: what a joined concept looks like

### Every definition is kept

```python
# Group 2: what a joined concept looks like


def test_every_definition_is_kept_with_its_proof(tmp_path):
    result = combine(
        tmp_path,
        page("blog", [concept("levain", definition="Fermented flour paste.")], trust_tier=5),
        page(
            "school",
            [concept("levain", definition="A living culture.", said_by="Ana Brook")],
            trust_tier=3,
        ),
    )
    [levain] = result.concepts
    assert [item.model_dump() for item in levain.definitions] == [
        {
            "text": "A living culture.",
            "excerpt": "a sentence about levain",
            "source_url": "https://school.example/",
            "said_by": "Ana Brook",
            "said_on": None,
            "trust_tier": 3,
        },
        {
            "text": "Fermented flour paste.",
            "excerpt": "a sentence about levain",
            "source_url": "https://blog.example/",
            "said_by": None,
            "said_on": None,
            "trust_tier": 5,
        },
    ]
```

Two pages define a levain. The blog comes first, but the school is more trusted, so its definition must be on top. The test compares every single box, so nothing can be lost or mixed up on the way: not the quote, not the address, and not who said it.

**If it fails,** you see what's missing or in the wrong place. If only the first definition is kept:

```text
Right contains one more item: {'text': 'Fermented flour paste.', ...}
```

### Which name wins

```python
def test_the_most_used_name_wins(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("levain", ["sourdough starter"])], trust_tier=1),
        page("b", [concept("sourdough starter", ["mother"])]),
        page("c", [concept("Sourdough starter")]),
    )
    assert names(result) == ["sourdough starter"]
    assert result.concepts[0].other_names == ["levain", "mother"]
```

```python
def test_the_most_trusted_source_decides_a_tie(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("levain", ["sourdough starter"])], trust_tier=5),
        page("b", [concept("sourdough starter")], trust_tier=2),
    )
    assert names(result) == ["sourdough starter"]
```

In the first test, the most trusted page says "levain", but two others say "sourdough starter". The most common name wins, and the rest become other names. In the second test, it's a tie, and the more trusted source decides.

**If it fails:** `assert ['levain'] == ['sourdough starter']`.

### Nothing is judged

```python
def test_nothing_is_called_contested_or_ranked_yet(tmp_path):
    [levain] = combine(
        tmp_path,
        page("a", [concept("levain", definition="A paste.")]),
        page("b", [concept("levain", definition="A gas.")]),
    ).concepts
    assert levain.contested is False
    assert levain.ring is None
```

One page says that a levain is a paste, and the other says it's a gas. That's clearly a contradiction, and still `contested` must be `False`. This test records your decision that we don't guess. When we add something that can judge, this test has to change, and that will remind us to do it on purpose.

### The same page twice

```python
def test_the_same_page_twice_changes_nothing(tmp_path):
    one = page(
        "a",
        [concept("levain"), concept("dough")],
        [person("Ana Brook")],
        [link("levain", "dough")],
    )
    assert combine(tmp_path / "twice", one, one) == combine(tmp_path / "once", one)
```

**What could go wrong:** a page is passed in twice by accident. Without protection, its definitions would appear twice, and in section 06 it might count as two sources.

The test compares two whole results: one with the page twice, and one with the page once. They must be equal.

## Group 3: people and links

### People

```python
# Group 3: people and links


def test_a_person_is_listed_once_with_every_reason(tmp_path):
    result = combine(
        tmp_path,
        page("a", people=[person("Ana Brook", "Wrote about starters.")]),
        page("b", people=[person("ana brook", "Ran a bakery."), person("A. Brook")]),
    )
    assert [item.name for item in result.people] == ["Ana Brook", "A. Brook"]
    reasons = result.people[0].why_they_matter
    assert [(reason.statement, reason.source_url) for reason in reasons] == [
        ("Wrote about starters.", "https://a.example/"),
        ("Ran a bakery.", "https://b.example/"),
    ]
```

"Ana Brook" and "ana brook" are one person with two reasons, and each reason keeps its own address. "A. Brook" stays separate, because we can't know.

### Links follow

```python
def test_links_follow_the_joined_concepts(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["levain", "chef"]), concept("wild yeast")]),
        page("b", [concept("levain")], links=[link("Wild yeast", "levain")]),
        page("c", links=[link("wild yeast", "chef")]),
    )
    ends = [(item.from_concept, item.to_concept, item.claim.source_url) for item in result.links]
    assert ends == [
        ("wild yeast", "sourdough starter", "https://b.example/"),
        ("wild yeast", "sourdough starter", "https://c.example/"),
    ]
```

Two links end at an other name: one at "levain", which has been joined, and one at "chef", which has no card of its own. Both must end at "sourdough starter" now. And both must stay, because each has its own proof.

**If it fails,** a link is missing. Here, other names lead nowhere:

```text
Right contains one more item: ('wild yeast', 'sourdough starter', 'https://c.example/')
```

### Links that lead nowhere

```python
@pytest.mark.parametrize(
    ("finish", "problem"),
    [
        ("oven", "one of its ends does not lead to one clear concept"),
        ("mother", "one of its ends does not lead to one clear concept"),
        ("levain", "both ends are the same concept"),
    ],
    ids=["unknown", "unclear", "itself"],
)
def test_links_that_lead_nowhere_are_dropped_and_traced(tmp_path, finish, problem):
    result = combine(
        tmp_path,
        page(
            "a",
            [
                concept("sourdough starter", ["levain", "mother"]),
                concept("vinegar culture", ["mother"]),
            ],
            links=[link("sourdough starter", finish)],
        ),
    )
    assert result.links == []
    assert last_event(tmp_path)["outputs"]["dropped_links"] == [
        {
            "link": f"sourdough starter -> {finish}",
            "source_url": "https://a.example/",
            "problem": problem,
        }
    ]
```

Three links that can't be drawn: to something unknown, to an unclear name, and to the concept itself. In each case there's no link, no crash, and one line that says why.

**If it fails** for "itself", you'll probably see an error from the schema:

```text
ValidationError: 1 validation error for Link
  Value error, a link cannot point from a concept to itself
```

That's the safety net from section 01, doing its job. But it would stop the whole merge because of one link, so `merge` should notice it first.

## Group 4: saved and written down

```python
# Group 4: saved and written down


def test_result_is_saved_and_traced(tmp_path):
    result = combine(tmp_path, page("a", [concept("levain")], [person("Ana Brook")]))
    saved = (tmp_path / "merged.json").read_text(encoding="utf-8")
    assert MergedFindings.model_validate_json(saved) == result
    event = last_event(tmp_path)
    assert (event["step"], event["decided_by"]) == ("merge", "code")
    assert event["reason"] == "learn about bread"
    assert event["inputs"] == {"clean_files": ["clean/a.txt"]}
    counts = {key: event["outputs"][key] for key in ("concepts", "people", "links")}
    assert counts == {"concepts": 1, "people": 1, "links": 0}
```

The file can be read back and is the same as the result. The diary line has the right step, the reason, the files that were used, and the counts.

```python
def test_no_pages_give_an_empty_result(tmp_path):
    assert combine(tmp_path) == MergedFindings(concepts=[], people=[], links=[])
```

No pages give an empty result, and no error. It could really happen: a run may stop at its budget before the first page has been read.

## Where this leaves us

If these 23 are green, cards are joined only for the two reasons you chose, the order of pages makes no difference, and every definition, reason and link keeps its proof.

Would you like to see a test fail for yourself? In `merge.py`, change `len(users) == 1` in `find_pair_to_join` to `len(users) >= 1`, and run the tests. Two fail. Read their names, and you'll know what you broke. Then change it back.
