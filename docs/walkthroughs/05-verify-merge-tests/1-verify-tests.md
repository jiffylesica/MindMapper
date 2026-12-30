# Part 1: The tests for verify

*Walkthrough 05 · [Overview](../05-verify-merge-tests.md) · Next: [Part 2, The tests for merge](2-merge-tests.md)*

## What all the tests share

```python
"""Acceptance tests for section 05, first half: verify. No model, no network."""
import json

import pytest

from MindMap.pipeline.verify import find_on_page, other_name_is_on_page, verify
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import Extraction, PageFindings
```

```python
TEXT = (
    "Sourdough bread is made without packaged yeast. Instead, bakers use a sourdough starter, "
    "a mix of flour and water[1] that has been left to ferment. "
    "The wild yeast in the starter makes the dough rise.\n"
    'Food writer Ana Brook calls the starter “the heart of the bakery”. '
    "Bakers can’t hurry it: the dough grew by 3.5 cm between 9–11 in the morning."
)
```

This is the sourdough page that you know from section 04, with a few changes. Each was put there to be difficult: a footnote mark, curly quote marks, a curly apostrophe in "can’t", a number with a point, and a long dash in "9–11".

```python
CONCEPT = {
    "excerpt": "a mix of flour and water that has been left to ferment",
    "definition": "A mix of flour and water that has been left to ferment.",
    "name": "sourdough starter",
    "other_names": ["starter"],
    "said_by": None,
}
PERSON = {
    "excerpt": 'Food writer Ana Brook calls the starter "the heart of the bakery".',
    "why_they_matter": "A food writer quoted on sourdough starters.",
    "name": "Ana Brook",
}
LINK = {
    "excerpt": "The wild yeast in the starter makes the dough rise.",
    "statement": "Wild yeast is part of a sourdough starter.",
    "from_concept": "wild yeast",
    "to_concept": "sourdough starter",
    "link_type": "is_part_of",
}
INVENTED = "It takes about seven days to make a starter."
```

One good card of each kind, and one invented sentence. Look at the first two: `CONCEPT` leaves out the `[1]`, and `PERSON` has straight quote marks. So they're not letter for letter what the page says. They're what a model would plausibly write.

```python
def check(run_dir, concepts=(), people=(), links=()):
    """Save the page as `read` would, and verify the given findings against it."""
    (run_dir / "clean").mkdir(parents=True, exist_ok=True)
    (run_dir / "clean" / "sourdough.txt").write_text(TEXT, encoding="utf-8")
    extraction = Extraction(
        source=Source(
            title="How sourdough works",
            url="https://baking.example/sourdough",
            trust_tier=5,
            source_type=SourceType.ARTICLE,
        ),
        clean_file="clean/sourdough.txt",
        findings=PageFindings.model_validate(
            {"concepts": list(concepts), "people": list(people), "links": list(links)}
        ),
        cost_usd=0.0,
    )
    return verify(extraction, run_dir, reason="learn about bread")
```

This helper saves the page in a temporary folder, as `read` would. Then it packs the cards into an `Extraction` and runs `verify`. The `()` after each kind of card means "none, unless I say so".

## Group 1: is the quote on the page?

### The same words are found

```python
# Group 1: is the quote on the page?


@pytest.mark.parametrize(
    "quote",
    [
        "The wild yeast in the starter makes the dough rise.",
        "the Wild Yeast in the starter",
        "makes the\n dough   rise",
        "flour and water that has been left to ferment",
        'the starter "the heart of the bakery"',
        "Bakers can't hurry it",
        "between 9-11 in the morning.",
    ],
    ids=["exact", "capitals", "spacing", "footnote", "quote marks", "apostrophe", "dash, at the end"],
)
def test_same_words_are_found(quote):
    assert find_on_page(quote, TEXT) is not None
```

**What could go wrong in real life:** honest cards disappear, and your map is missing things for no good reason.

This test runs seven times, each with a different harmless difference. The `ids` give each run a name. In the last one, the quote also goes up to the very last sign of the page, because that's an easy place to be off by one.

**If it fails,** the name tells you which difference isn't forgiven. This is what you see if `.casefold()` is missing:

```text
test_same_words_are_found[capitals]
AssertionError: assert None is not None
 +  where None = find_on_page('the Wild Yeast in the starter', ...)
```

`None` means "not found".

### Other words are not found

```python
@pytest.mark.parametrize(
    "quote",
    [
        INVENTED,
        "The yeast in the starter makes the dough rise.",
        "The wild yeast makes the dough rise.",
        "The wild yeast ... makes the dough rise.",
        "Sourdough bread is made with",
        "Bakers can",
        "the dough grew by 3",
        "Instead bakers use a sourdough starter",
        "",
    ],
    ids=[
        "invented",
        "a word left out",
        "a part left out",
        "a part replaced by dots",
        "half a word",
        "half of can't",
        "half a number",
        "a comma left out",
        "nothing",
    ],
)
def test_other_words_are_not_found(quote):
    assert find_on_page(quote, TEXT) is None
```

**What could go wrong:** something the page never said ends up on your map, with a quote that looks like proof.

Nine quotes, and each is wrong in its own way. "Half a word" is "made with" inside "made without". "Half of can't" says the opposite of the page. "A comma left out" shows how strict we are: nothing about the meaning changed, and it's refused all the same. That's a choice, and this test records it. If we ever decide to forgive commas, this is the test to change.

**If it fails,** you see the quote that got through. Without the line for numbers in the pattern:

```text
test_other_words_are_not_found[half a number]
AssertionError: assert 'the dough grew by 3' is None
```

### The page's own words come back

```python
def test_the_pages_own_words_come_back():
    found = find_on_page("A MIX of flour  and water that has", TEXT)
    assert found == "a mix of flour and water[1] that has"
    assert found in TEXT
```

**What could go wrong:** the map shows the model's version, and somebody who looks for it on the page doesn't find it.

**If it fails,** pytest puts the two texts under each other and marks the differences. This happens if the function returns what it was asked for:

```text
AssertionError: assert 'A MIX of flo...ater that has' == 'a mix of flo...r[1] that has'
  - a mix of flour and water[1] that has
  ? ^^^^^                   ---
  + A MIX of flour  and water that has
  ? ^^^^^          +
```

The line with `-` is what we expected, and the line with `+` is what we got.

### Other names may be in the plural

```python
@pytest.mark.parametrize("name", ["baker", "dish", "pastry"])
def test_other_name_may_be_in_the_plural_on_the_page(name):
    assert other_name_is_on_page(name, "Bakers fill their dishes with pastries.")


@pytest.mark.parametrize("name", ["bake", "pastr"])
def test_part_of_a_word_is_not_an_other_name(name):
    assert not other_name_is_on_page(name, "Bakers fill their dishes with pastries.")
```

**What could go wrong:** the page says "ANNs", the model writes "ANN", and a good name is lost. That really happened on the first real page. The first test tries the three usual endings. The second is the other side: a piece of a word isn't a name.

## Group 2: what stays and what goes

### Good cards stay

```python
# Group 2: what stays and what goes


def test_supported_findings_stay(tmp_path):
    result = check(tmp_path, [CONCEPT], [PERSON], [LINK])
    assert [concept.name for concept in result.findings.concepts] == ["sourdough starter"]
    assert [person.name for person in result.findings.people] == ["Ana Brook"]
    assert [link.from_concept for link in result.findings.links] == ["wild yeast"]
    assert result.rejected == []
```

The simplest promise: three good cards go in, three come out, and nothing is rejected. A `verify` that throws out everything would fail here.

### Every excerpt that's kept is really there

```python
def test_kept_excerpts_are_really_on_the_page(tmp_path):
    # CONCEPT leaves out a footnote mark, and PERSON has straight quote marks.
    capitals = {"excerpt": LINK["excerpt"].upper()}
    findings = check(tmp_path, [CONCEPT], [PERSON], [LINK | capitals]).findings
    for item in [*findings.concepts, *findings.people, *findings.links]:
        assert item.excerpt in TEXT
```

This is the central promise of the whole project, written as a test. For everything that's left, the excerpt is on the page, *letter for letter*, using the simple `in`.

All three quotes differ a little from the page on purpose. The link's is even in capitals. If `verify` forgets to put in the page's own words for one kind of card, this test notices. My first version of the test used a perfect quote for the link, so it couldn't notice.

**If it fails,** you see the words that aren't on the page:

```text
AssertionError: assert 'THE WILD YEAST IN THE STARTER MAKES THE DOUGH RISE.' in 'Sourdough bread is made ...'
```

### Cards without proof go

```python
@pytest.mark.parametrize(
    ("quote", "problem"),
    [
        (INVENTED, "the quote is not on the page"),
        ("the dough", "the quote is too short to prove anything"),
    ],
    ids=["invented", "too short"],
)
def test_items_without_proof_go(tmp_path, quote, problem):
    bad = {"excerpt": quote}
    result = check(tmp_path, [CONCEPT | bad, CONCEPT], [PERSON | bad], [LINK | bad])
    assert len(result.findings.concepts) == 1  # the good one stays
    assert result.findings.people == []
    assert result.findings.links == []
    assert [item.kind for item in result.rejected] == ["concept", "person", "link"]
    assert {item.problem for item in result.rejected} == {problem}
```

It runs twice: once with the invented sentence, and once with "the dough", which is on the page but too short. Each time, a bad card of each kind goes in, together with one good concept.

`CONCEPT | bad` makes a copy of the good card with a different quote. You've seen `|` in the tests of section 01.

It checks four things: the good card stays, the bad ones are gone, there's a record for each kind, and each record has the right reason. The last one matters. "Too short" and "not on the page" are different problems.

**If it fails,** you see how many got through. With a limit of 2 words, "the dough" is accepted:

```text
test_items_without_proof_go[too short]
AssertionError: assert 2 == 1
```

### Three words are enough

```python
def test_three_words_are_enough(tmp_path):
    result = check(tmp_path, [CONCEPT | {"excerpt": "the dough rise"}])
    assert len(result.findings.concepts) == 1
```

The other side of the limit. If somebody raises it to 4, the test above still passes, and only this one fails, with `assert 0 == 1`. A limit always needs a test on each side.

### A person whose name is wrong

```python
def test_person_whose_name_is_not_on_the_page_goes(tmp_path):
    result = check(tmp_path, people=[PERSON | {"name": "Anna Brook"}])
    assert result.findings.people == []
    assert [(item.kind, item.text) for item in result.rejected] == [("person", "Anna Brook")]
```

The quote is fine, but the page says "Ana", and the card says "Anna".

**What could go wrong:** your map shows a person who doesn't exist. **If it fails,** you see them:

```text
AssertionError: assert [FoundPerson(...'Anna Brook')] == []
```

```python
def test_a_persons_name_may_not_be_in_the_plural(tmp_path):
    result = check(tmp_path, people=[PERSON | {"name": "Baker"}])  # the page says "Bakers"
    assert result.findings.people == []
```

For people, we don't forgive a plural. The page says "Bakers", and that isn't a person called Baker.

### Invented details

```python
def test_invented_details_go_but_the_concept_stays(tmp_path):
    details = {"other_names": ["starter", "baker", "levain"], "said_by": "Louis Pasteur"}
    result = check(tmp_path, [CONCEPT | details])
    [concept] = result.findings.concepts
    assert concept.other_names == ["starter", "baker"]  # the page says "Bakers"
    assert concept.said_by is None
    assert [(item.kind, item.text) for item in result.rejected] == [
        ("other_name", "levain"),
        ("said_by", "Louis Pasteur"),
    ]
```

The concept has its proof, but "levain" and Louis Pasteur aren't on the page. The concept must stay, *without* them. "Starter" is on the page and stays, and so does "baker", because the page says "Bakers".

**What could go wrong:** your map claims that a famous person said something. **If it fails:**

```text
AssertionError: assert 'Louis Pasteur' is None
```

```python
def test_speaker_who_is_on_the_page_stays(tmp_path):
    [concept] = check(tmp_path, [CONCEPT | {"said_by": "Ana Brook"}]).findings.concepts
    assert concept.said_by == "Ana Brook"
```

And again the other side. A `verify` that always empties the box would pass the test above. It fails here.

## Group 3: saved and written down

```python
# Group 3: saved and written down


def test_result_is_saved_with_its_source(tmp_path):
    result = check(tmp_path, [CONCEPT])
    assert result.source.url == "https://baking.example/sourdough"
    saved = (tmp_path / "verified" / "sourdough.json").read_text(encoding="utf-8")
    assert type(result).model_validate_json(saved) == result
```

The file must hold exactly what the function gave back. `type(result)` is the class of the result, `VerifiedPage`, so the saved text is read back into the same shape, and compared.

```python
def test_diary_says_what_was_rejected_and_why(tmp_path):
    check(tmp_path, [CONCEPT, CONCEPT | {"name": "seven days", "excerpt": INVENTED}])
    [line] = (tmp_path / "trace.jsonl").read_text().splitlines()
    event = json.loads(line)
    assert (event["step"], event["decided_by"]) == ("verify", "code")
    assert event["reason"] == "learn about bread"
    assert event["inputs"] == {"clean_file": "clean/sourdough.txt"}
    assert event["outputs"]["concepts"] == 1
    assert event["outputs"]["rejected"] == [
        {
            "kind": "concept",
            "name": "seven days",
            "text": INVENTED,
            "problem": "the quote is not on the page",
        }
    ]
```

**What could go wrong:** in a month, you wonder why an idea isn't on your map, and there's no trace of it.

One line in the diary, with the reason that was passed in, the file that was checked, and the full record of what was rejected. `[line] = ...` only works if there's exactly one line, so that's checked too.

**If it fails,** you see what's missing:

```text
AssertionError: assert [] == [{'kind': 'co...on the page'}]
  Right contains one more item: {'kind': 'concept', 'name': 'seven days', ...}
```

## Where this leaves us

If these 33 are green, no quote gets through that isn't on the page, harmless differences don't cost you a card, and everything that's removed is on record.

**Next:** [Part 2, The tests for merge](2-merge-tests.md)
