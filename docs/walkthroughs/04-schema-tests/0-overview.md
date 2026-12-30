# Walkthrough 04: schema tests and toy fixtures

*Before this: [Walkthrough 03, src/MindMap/schema.py](../03-schema/0-overview.md) · After this: [Lecture 02, Talking to a language model, and keeping receipts](../../lectures/02-llm-client-and-trace/0-overview.md) · [Reading guide](../../README.md)*

Covers `tests/test_schema.py` and `fixtures/toy/`. The code being tested is explained in [walkthrough 03](../03-schema/0-overview.md). All 38 tests pass (checked 2026-12-27).

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a failure.

## 1. Purpose and big picture

### The whole idea in one minute

A bank trains a machine to spot fake banknotes. How would you test it?

- Feed it **real notes**. It must accept every one.
- Take a real note and spoil **exactly one thing**: the wrong colour, or a missing number. It must refuse every one.

If it accepts a note with the wrong colour, you know at once which check is missing.

```mermaid
flowchart TD
    good["A good example<br/>from fixtures/toy/"]:::input --> asis["Use it as it is"]:::work --> accept["Must be accepted"]:::good
    good --> spoil["Spoil exactly<br/>one thing"]:::work --> refuse["Must be refused"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

(A test *passes* when the schema does the right thing. For spoiled data, the right thing is to refuse it.)

| At the bank | In the code |
|---|---|
| The machine | `schema.py` |
| A real note | A **fixture**: a small file of known, good data |
| A spoiled note | The fixture with one change |
| "Refused!" | `ValidationError` |

### The 38 checks at a glance

| Group | What it promises | Tests |
|---|---|---|
| 1 | Fixed lists hold exactly the right answers | 3 |
| 2 | Good data is accepted and survives saving | 9 |
| 3 | A bad concept is refused | 7 |
| 4 | A bad definition or source is refused, every allowed tier limit is accepted, and dates are read properly | 11 |
| 5 | Nothing gets in without a source, and links make sense | 8 |

## 2. Block by block

### First, three pieces of Python

**1. Spoiling a copy with `|`.** It merges two dictionaries, and the right-hand one wins:

```python
good = {"name": "brake", "importance": 0.8}
print(good | {"importance": 1.1})
print(good)
```
```text
{'name': 'brake', 'importance': 1.1}
{'name': 'brake', 'importance': 0.8}
```

The original is unchanged, so each test starts from clean data.

**2. Expecting an error with `pytest.raises`.** The code inside *must* fail with that error:

```python
import pytest

with pytest.raises(ValueError):
    int("banana")
print("it failed, as it should")
```
```text
it failed, as it should
```

If the code inside did *not* fail, the test would.

**3. Collecting answers in a set.** `{... for r in ...}` gathers values without caring about order:

```python
print({word.upper() for word in ["a", "b"]} == {"B", "A"})
```
```text
True
```

(The `# ----------` lines in the test file are only headings.)

### Getting ready: imports and the fixture loader

```python
"""Acceptance tests for section 01: the ontology schema.

They fail (ImportError first) until you write src/MindMap/schema.py.
Spec: docs/lectures/01-ontology-schema/0-overview.md. Fixtures: fixtures/toy/.
"""
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from MindMap.schema import (
    Claim,
    Concept,
    Definition,
    FieldSummary,
    Link,
    LinkType,
    Person,
    Ring,
    Source,
    SourceType,
)

FIXTURES = Path(__file__).parent.parent / "fixtures" / "toy"


def load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())
```

- **The opening note** was written before `schema.py` existed. It says the tests fail at first. They pass now.
- **The long import** lists the names `schema.py` must provide. If one is missing, the file can't even load and no test runs.
- `FIXTURES` finds the folder starting from this file (`__file__`), so the tests work wherever you run them from. With a `Path`, `/` joins folder names.
- `load` reads one JSON file and gives back a dictionary.
- **Why this way.** The rejected alternative is typing the example data into every test. Then one small change would mean editing dozens of places.

### Group 1: do the lists hold exactly the right answers?

```python
def test_ring_values():
    assert {r.value for r in Ring} == {"core", "inner", "outer"}
```

```python
def test_link_types_are_exactly_four():
    assert {t.value for t in LinkType} == {
        "is_a_kind_of",
        "is_part_of",
        "is_used_for",
        "is_related_to",
    }
```

```python
def test_source_types():
    assert {t.value for t in SourceType} == {"reference", "glossary", "article", "paper", "dataset"}
```

- **How they check.** Collect every allowed value into a set, and compare it with the expected set.
- **Mistake they catch.** A missing answer *or an extra one*. Adding a fifth link type fails on purpose, because that is a design decision and shouldn't slip in unnoticed.

### Group 2: is good data accepted?

**The round trip**

```python
@pytest.mark.parametrize(
    ("model", "fixture"),
    [
        (Source, "source_valid.json"),
        (Definition, "definition_valid.json"),
        (Claim, "claim_valid.json"),
        (Concept, "concept_valid.json"),
        (Concept, "concept_contested.json"),
        (Person, "person_valid.json"),
        (Link, "link_valid.json"),
        (FieldSummary, "field_summary_valid.json"),
    ],
)
def test_valid_fixture_loads_and_round_trips(model, fixture):
    obj = model.model_validate(load(fixture))
    again = model.model_validate_json(obj.model_dump_json())
    assert again == obj
```

`parametrize` runs this one test eight times, once for each pair in the list. Each run goes like this:

```mermaid
flowchart TD
    f["Fixture file"]:::input -->|load and check| o["Object"]:::work
    o -->|save as JSON text| t["Text"]:::input
    t -->|load and check again| a["Second object"]:::work
    a --> same{"Same as<br/>the first?"}:::work
    same -->|yes| p["Pass"]:::good
    same -->|no| x["Fail"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

- **Mistake it catches.** Anything lost or changed by saving. That matters because runs are saved and replayed (principle 8).
- **It protects the other tests too.** They all start from these fixtures. If a fixture were already bad, the "must be refused" tests would pass for the wrong reason.
- **What it does not prove.** That the rules are strict. A model with no rules at all would also pass.

**The defaults**

```python
def test_concept_defaults_for_a_bare_concept():
    c = Concept(name="wheel")
    assert c.other_names == []
    assert c.ring is None
    assert c.importance == 0.0
    assert c.definitions == []
    assert c.plain_english is None
    assert c.contested is False
```

- **How it checks.** Give only a name, then look at every other box.
- **Mistake it catches.** Making something required too early. Extract creates concepts before rank knows their ring.

### Group 3: is a bad concept refused?

All of these start from `concept_valid.json`: the concept *brake*, with **one** definition and a plain-English text. Each spoils one thing.

```python
def test_concept_ring_must_be_a_known_ring():
    data = load("concept_valid.json") | {"ring": "middle"}
    with pytest.raises(ValidationError):
        Concept.model_validate(data)
```

*Spoiled:* the ring is `"middle"`, which isn't on the list.

```python
@pytest.mark.parametrize("bad", [-0.1, 1.1])
def test_importance_must_be_between_0_and_1(bad):
    with pytest.raises(ValidationError):
        Concept.model_validate(load("concept_valid.json") | {"importance": bad})
```

*Spoiled:* importance is just below 0, then just above 1. Testing **just outside** each limit is deliberate, because that's where "off by a little" mistakes hide.

```python
def test_empty_name_rejected():
    with pytest.raises(ValidationError):
        Concept.model_validate(load("concept_valid.json") | {"name": ""})
```

*Spoiled:* the name is empty.

```python
def test_contested_needs_at_least_two_definitions():
    data = load("concept_valid.json") | {"contested": True}  # only one definition
    with pytest.raises(ValidationError):
        Concept.model_validate(data)
```

*Spoiled:* it's marked contested but still has one definition. This tests a rule about two boxes at once.

```python
def test_plain_english_needs_a_sourced_definition():
    data = load("concept_valid.json") | {"definitions": []}
    with pytest.raises(ValidationError):
        Concept.model_validate(data)
```

*Spoiled:* the definitions are removed, but the plain-English text is still there. That would be an explanation with no source.

```python
def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError):
        Concept.model_validate(load("concept_valid.json") | {"colour": "red"})
```

*Spoiled:* an extra box called `colour`. This is the typo catcher.

- **Why not check the error's wording?** The rejected alternative is comparing the message text. Messages can change between versions of Pydantic, and the tests would break for no good reason.
- **The cost of that choice.** The tests accept *any* `ValidationError`. Spoiling only one thing keeps that safe.

### Group 4: is a bad definition or source refused?

```python
@pytest.mark.parametrize("bad", [0, 8])
def test_trust_tier_range_on_definition(bad):
    with pytest.raises(ValidationError):
        Definition.model_validate(load("definition_valid.json") | {"trust_tier": bad})
```

```python
@pytest.mark.parametrize("bad", [0, 8])
def test_trust_tier_range_on_source(bad):
    with pytest.raises(ValidationError):
        Source.model_validate(load("source_valid.json") | {"trust_tier": bad})
```

*Spoiled:* tier 0, then tier 8. Once again, just outside 1 to 7.

```python
@pytest.mark.parametrize("good", [1, 7])
def test_lowest_and_highest_trust_tiers_are_accepted(good):
    source = Source.model_validate(load("source_valid.json") | {"trust_tier": good})
    definition = Definition.model_validate(load("definition_valid.json") | {"trust_tier": good})
    assert source.trust_tier == good
    assert definition.trust_tier == good
```

This is the other half of the pair: *good* data at both ends of the allowed range.

- **How it checks.** Give a source and a definition tier 1, then tier 7. Both must be accepted, and must keep the number they were given.
- **Mistake it catches.** Limits that are too tight. If someone set the top tier to 5, the tests for 0 and 8 would still pass, because 0 and 8 would still be refused. Only this test would fail.
- **Why this way.** The rejected alternative is trusting the fixtures to cover it. Their tiers only go from 1 to 4, so tier 7 was never tried.
- **Syntax.** `== good` compares with whichever number this run was given.
- **Trap.** Refusing bad data and accepting good data are two separate promises. Testing one doesn't test the other.

```mermaid
flowchart TD
    t0["Tier 0"]:::input --> r1["Refused"]:::bad
    t1["Tier 1"]:::input --> a1["Accepted"]:::good
    t7["Tier 7"]:::input --> a2["Accepted"]:::good
    t8["Tier 8"]:::input --> r2["Refused"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

```python
def test_definition_without_source_url_rejected():
    data = load("definition_valid.json")
    del data["source_url"]
    with pytest.raises(ValidationError):
        Definition.model_validate(data)
```

*Spoiled:* the source is removed completely. `del` deletes a key. (`|` can only add or replace.)

```python
def test_definition_without_excerpt_rejected():
    data = load("definition_valid.json")
    del data["excerpt"]
    with pytest.raises(ValidationError):
        Definition.model_validate(data)
```

*Spoiled:* the quote is removed. This test came with version 2. If someone made `excerpt` optional, definitions without proof could reach the map, and only this test would notice.

```python
def test_source_url_must_be_http_or_https():
    with pytest.raises(ValidationError):
        Source.model_validate(load("source_valid.json") | {"url": "ftp://example.org/x"})
```

*Spoiled:* an address that starts with `ftp://`.

```python
def test_source_type_must_be_known():
    with pytest.raises(ValidationError):
        Source.model_validate(load("source_valid.json") | {"source_type": "blog"})
```

*Spoiled:* the type is `"blog"`, which isn't one of the five.

```python
def test_source_date_is_parsed_to_a_date():
    s = Source.model_validate(load("source_valid.json"))
    assert (s.date.year, s.date.month, s.date.day) == (2024, 5, 1)
```

This one is different: it's good data. The file holds the *text* `"2024-05-01"`. Text has no `.year`, so this passes only if Pydantic turned it into a real date.

### Group 5: does everything carry its evidence?

```python
@pytest.mark.parametrize("field", ["statement", "source_url", "excerpt"])
def test_claim_needs_all_three_parts_non_empty(field):
    with pytest.raises(ValidationError):
        Claim.model_validate(load("claim_valid.json") | {field: ""})
```

*Spoiled:* each part of the claim in turn is made empty. In `{field: ""}`, `field` has no quotes, so Python uses its value: first `"statement"`, then `"source_url"`, then `"excerpt"`.

```python
def test_person_needs_at_least_one_sourced_reason():
    with pytest.raises(ValidationError):
        Person.model_validate(load("person_valid.json") | {"why_they_matter": []})
```

*Spoiled:* a person with an empty list of reasons. Each reason is a `Claim`, so "at least one reason" also means "at least one source and one quote".

```python
def test_link_carries_a_claim():
    data = load("link_valid.json")
    del data["claim"]
    with pytest.raises(ValidationError):
        Link.model_validate(data)
```

*Spoiled:* a link with no evidence.

```python
def test_link_type_must_be_one_of_four():
    with pytest.raises(ValidationError):
        Link.model_validate(load("link_valid.json") | {"link_type": "is_the_opposite_of"})
```

*Spoiled:* an invented kind of relationship.

```python
def test_link_cannot_point_at_itself():
    with pytest.raises(ValidationError):
        Link.model_validate(load("link_valid.json") | {"to_concept": "brake"})
```

*Spoiled:* the link now goes from brake to brake. **Trap:** this relies on the fixture's `from_concept` being `"brake"`. If you change the fixture, change this test too.

```python
def test_field_summary_needs_core_concepts():
    with pytest.raises(ValidationError):
        FieldSummary.model_validate(load("field_summary_valid.json") | {"core_concepts": []})
```

*Spoiled:* a summary that names no core concepts.

### The fixtures

Eight small files in `fixtures/toy/`. Everything in them is invented, and `example.org` is an address reserved for examples.

| File | What it holds |
|---|---|
| `source_valid.json` | A bicycle overview page, tier 2 |
| `definition_valid.json` | What a brake is, according to one source, with its quote |
| `claim_valid.json` | "A brake slows a bicycle...", with its quote |
| `concept_valid.json` | *Brake*: core, one definition, a plain-English text |
| `concept_contested.json` | *Gear*: two different definitions |
| `person_valid.json` | An invented inventor, with one reason and its quote |
| `link_valid.json` | *Brake* is part of *bicycle* |
| `field_summary_valid.json` | Bicycles in one sentence |

**Trap:** `concept_valid.json` must keep exactly one definition and `contested: false`. Several tests depend on it.

### What these tests do *not* check

- That a quote really appears on a page (section 05).
- That a web address leads anywhere (section 03).
- That the *right* rule refused the data, only that something did.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest tests/test_schema.py -q
```

To see every test by name:

```bash
.venv/bin/python -m pytest tests/test_schema.py -v
```

Predict first (optional):

1. How many lines will the second command show for the round-trip test?
2. If you deleted the `Person` class from `schema.py`, how many tests would run?

Answers: (1) Eight, one for each pair. (2) None. The import at the top would fail before any test starts.

## 4. Experiment (optional)

Put each change back afterwards.

1. Delete the `"date"` line from `source_valid.json`. What fails?
2. Set `"importance"` to `1.0` in `concept_valid.json`. Does anything fail?
3. Set `"contested"` to `true` in `concept_valid.json`. What fails?

Answers:

1. One: `test_source_date_is_parsed_to_a_date`, because the date is now `None` and `None` has no `.year`. The round trip still passes, since `date` can be skipped.
2. Nothing. 1.0 is exactly on the limit, and the limit itself is allowed.
3. One: the round trip for `concept_valid.json`. The fixture is no longer good data. Notice what *doesn't* fail: the "must be refused" tests for concepts still pass, but now for the wrong reason. This is how the round trip protects the others.

## 5. Explain-back checklist

- [ ] I can say why each bad-data test starts from good data and changes one thing.
- [ ] I can say what the round trip proves, and what it doesn't.
- [ ] I can say why the limits are tested with 0 and 8, not 100, and why 1 and 7 are tested too.
- [ ] I can say how a test could pass for the wrong reason.
- [ ] I can say why the schema checks only that a quote is *present*.

Docs: [parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html) · [raises](https://docs.pytest.org/en/stable/reference/reference.html) · [Pydantic models](https://pydantic.dev/docs/validation/latest/concepts/models/)
