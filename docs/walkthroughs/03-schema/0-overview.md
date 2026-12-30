# Walkthrough 03: `src/MindMap/schema.py` (the ontology schema)

*Before this: [Lecture 01, The ontology schema](../../lectures/01-ontology-schema/0-overview.md) · After this: [Walkthrough 04, schema tests and toy fixtures](../04-schema-tests/0-overview.md) · [Reading guide](../../README.md)*

Matches the code as it exists on 2026-12-27 (version 2: definitions and people keep their quote). The reasons behind the design are in [lecture 01](../../lectures/01-ontology-schema/0-overview.md). The tests are explained in [walkthrough 04](../04-schema-tests/0-overview.md).

Tiny examples were run on Pydantic 2.14.4. Long error messages also end with a help link, which is left out. In the flowcharts, blue is data, purple is work being done, green is a good result and red is an error.

## 1. Purpose and big picture

### The whole idea in one minute

In lecture 00, a class makes a poster from **index cards**. This file designs those cards. It prints eight kinds, each with labelled boxes and rules. A card that breaks a rule is refused on the spot, with a note saying which box is wrong.

```mermaid
flowchart TD
    raw["Raw data<br/>a dictionary or JSON"]:::input --> card{"Does it fit<br/>the card?"}:::work
    card -->|yes| obj["A checked object<br/>safe to pass on"]:::good
    card -->|no| err["ValidationError<br/>names the bad box"]:::bad
    obj --> next["Merge, rank,<br/>graph, viewer..."]:::work
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| Card | What one card holds |
|---|---|
| `Source` | One web page we used |
| `Definition` | What an idea means according to one source, with the quote |
| `PlainEnglish` | A simple explanation for newcomers |
| `Claim` | A statement, its source, and the exact quote |
| `Concept` | One idea on the map |
| `Person` | Someone who matters to the field |
| `Link` | How two ideas are related |
| `FieldSummary` | The whole field in a nutshell |

### How the cards fit together

```mermaid
flowchart TD
    concept["<b>Concept</b>"]:::input -->|zero or more| def["Definition"]:::work
    concept -->|zero or one| plain["PlainEnglish"]:::work
    link["<b>Link</b>"]:::input -->|exactly one| claim["Claim"]:::work
    link -.->|mentions two by name| concept
    person["<b>Person</b>"]:::input -->|one or more| claim
    alone["<b>On their own</b><br/>Source, FieldSummary"]:::input
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

A solid arrow means "contains". The dotted one means "only mentions the name".

## 2. Block by block

### First, how to read one line

Nearly every line in this file has the same shape. Take this one:

`importance: float = Field(default=0.0, ge=0.0, le=1.0)`

| Piece | Meaning |
|---|---|
| `importance` | The box's label |
| `: float` | It holds a decimal number |
| `default=0.0` | If skipped, use 0.0 |
| `ge=0.0, le=1.0` | It must be from 0 to 1 |

**One question decides whether a box is required: does it have a default?** An `=` sign alone doesn't tell you. Look at three boxes side by side:

```python
from pydantic import BaseModel, Field

class Card(BaseModel):
    title: str = Field(min_length=1)
    note: str | None = None
    score: float = Field(default=0.0, ge=0.0)

print({name: box.is_required() for name, box in Card.model_fields.items()})
```
```text
{'title': True, 'note': False, 'score': False}
```

`title` has an `=`, but `Field(min_length=1)` carries only a rule and no default. So it's required.

### Group 1: the tools and shared rules

*Question: what does every card need?*

```python
"""Ontology schema (section 01): the typed shapes every stage passes around.

Spec: docs/lectures/01-ontology-schema/0-overview.md. Tests: tests/test_schema.py.
"""
import datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

# Trust tiers run from 1 (most trusted) to 7 (least trusted); see config/MindMap.toml.
MIN_TRUST_TIER = 1
MAX_TRUST_TIER = 7

# Only real web addresses count as a source. Annotated attaches the rule to the type,
# so it can be reused on a single field or inside a list.
WebAddress = Annotated[str, Field(pattern=r"^https?://")]
```

**The imports**

- `datetime` is for dates. We import the whole module and write `datetime.date`. You'll see why at `Source`.
- `Enum` makes fixed lists of answers.
- `Annotated` attaches a rule to a type.
- The four Pydantic names are the form (`BaseModel`), its settings (`ConfigDict`), its small print (`Field`) and your own rules (`model_validator`).

**The two constants.** `MIN_TRUST_TIER` and `MAX_TRUST_TIER` give the limits names. `le=MAX_TRUST_TIER` explains itself; a bare `7` would not.

**`WebAddress`: a type of our own.** It means "text, but it must look like a web address". The pattern `^https?://` reads like this:

| Piece | Means |
|---|---|
| `^` | At the very start |
| `http` | These letters |
| `s?` | An `s`, or no `s` |
| `://` | These characters |

- **Why this way.** Three cards have a single web address and one has a list of them. With one shared type, the rule is written once. The rejected alternative is repeating the pattern in each card, where one mistyped copy could go unnoticed.
- **Trap.** It checks only how the text *starts*. `"http://"` alone passes. Whether the page exists is found out when it's fetched (section 03).

### Group 2: the drop-down lists

*Question: which answers are allowed?*

```python
class Ring(str, Enum):
    CORE = "core"
    INNER = "inner"
    OUTER = "outer"
```

```python
class SourceType(str, Enum):
    REFERENCE = "reference"
    GLOSSARY = "glossary"
    ARTICLE = "article"
    PAPER = "paper"
    DATASET = "dataset"
```

```python
class LinkType(str, Enum):
    IS_A_KIND_OF = "is_a_kind_of"
    IS_PART_OF = "is_part_of"
    IS_USED_FOR = "is_used_for"
    IS_RELATED_TO = "is_related_to"
```

These aren't cards. Each is a list of allowed answers for *one box* on a card.

`(str, Enum)` gives each answer two natures: it's a choice from a fixed list, and it's real text. Here is what that does:

```python
from enum import Enum

class Size(str, Enum):
    SMALL = "small"

print(Size("small") is Size.SMALL)
print(Size.SMALL == "small")
print(Size.SMALL)
print(Size.SMALL.value)
```
```text
True
True
Size.SMALL
small
```

- **Why this way.** The rejected alternative is plain text plus a comment listing the choices. Nothing would enforce the comment.
- **Trap.** Printing a member shows its full name (the third line). Use `.value` when you want just the text.
- `LinkType` has exactly four members on purpose. Adding a fifth is a change to the frozen schema.

### Group 3: the rule every card shares

*Question: what happens to a box we didn't print?*

```python
class StrictModel(BaseModel):
    """Base for every model: unknown fields are an error, not silently dropped."""

    model_config = ConfigDict(extra="forbid")
```

By default, Pydantic silently throws away boxes it doesn't know. This setting makes them an error. All eight cards inherit from `StrictModel`, so all eight get it.

- **Why this way.** The rejected alternative is repeating the setting in eight classes and hoping never to forget one.
- **Trap in the name.** This is *not* Pydantic's "strict mode". Text such as `"3"` is still converted to a number. Only unknown boxes are refused.

### Group 4: where things come from

*Question: how do we know something is true?*

**`Source`: one web page**

```python
class Source(StrictModel):
    title: str = Field(min_length=1)
    url: WebAddress
    # `datetime.date`, not `date`: a field called `date` would hide the type name.
    date: datetime.date | None = None
    trust_tier: int = Field(ge=MIN_TRUST_TIER, le=MAX_TRUST_TIER)
    source_type: SourceType
```

| Box | Required? | Rule |
|---|---|---|
| `title` | Yes | Not empty |
| `url` | Yes | Looks like a web address |
| `date` | No | A real date, or None |
| `trust_tier` | Yes | 1 to 7 |
| `source_type` | Yes | One of the five kinds |

- **Why `date` can be skipped.** Many pages don't show one. `None` honestly says "unknown".
- **Trap: the name `date`.** The box is called `date`, and so is Python's date type. Inside the class, the box's name would hide the type. Writing `datetime.date` avoids the clash, and that's what the comment in the code is about.

**`Definition`: what one source says an idea means**

```python
class Definition(StrictModel):
    text: str = Field(min_length=1)
    excerpt: str = Field(min_length=1)  # the page's own words that support the text
    source_url: WebAddress
    said_by: str | None = None
    said_on: datetime.date | None = None
    trust_tier: int = Field(ge=MIN_TRUST_TIER, le=MAX_TRUST_TIER)
```

- `text` is written in plain words, and `excerpt` is copied from the page. Side by side, a reader can see if one supports the other.
- `excerpt` and `source_url` have no default, so a definition without a quote or a source is refused. `excerpt` was added in version 2.
- `said_by` and `said_on` can be skipped, because pages often don't say.
- **Why this way.** It keeps only the source's address, not a whole `Source` card inside. That keeps it small and easy to check alone.

**`PlainEnglish`: the simple version**

```python
class PlainEnglish(StrictModel):
    text: str = Field(min_length=1)
    readability_score: float | None = None  # computed later, so unknown at first
```

The score is worked out in a later step, so it starts as `None`, meaning "not measured yet". A 0 there would wrongly say "measured, and terrible".

**`Claim`: the most important card in the project**

```python
class Claim(StrictModel):
    """A statement plus where it came from. No claim without a source."""

    statement: str = Field(min_length=1)
    source_url: WebAddress
    excerpt: str = Field(min_length=1)
```

This is "no claim without a source" (principle 7), written as code. All three boxes are required, and none may be empty.

- **Why this way.** The rejected alternative is making `excerpt` optional. Unsupported claims would then get through.
- **Trap.** `min_length=1` counts a single space as text, so `" "` passes.
- **What it doesn't check:** whether the quote is really on the page. The verify stage does that (section 05).

### Group 5: the map itself

*Question: what goes on the poster?*

**`Concept`: one idea**

```python
class Concept(StrictModel):
    name: str = Field(min_length=1)
    other_names: list[str] = Field(default_factory=list)
    ring: Ring | None = None  # extraction creates concepts before ranking assigns rings
    importance: float = Field(default=0.0, ge=0.0, le=1.0)
    definitions: list[Definition] = Field(default_factory=list)
    plain_english: PlainEnglish | None = None
    contested: bool = False

    @model_validator(mode="after")
    def check_definitions_match_flags(self) -> "Concept":
        if self.contested and len(self.definitions) < 2:
            raise ValueError("a contested concept needs at least 2 definitions")
        if self.plain_english is not None and len(self.definitions) < 1:
            raise ValueError("plain_english needs at least 1 sourced definition")
        return self
```

**The boxes.** Only `name` is required, because a concept is filled in gradually:

```mermaid
flowchart TD
    a["<b>Extract</b><br/>name, definitions"]:::work --> b["<b>Merge</b><br/>other_names, contested"]:::work
    b --> c["<b>Rank</b><br/>importance, ring"]:::work --> d["<b>Explain</b><br/>plain_english"]:::work
    d --> e["A complete concept"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

`default_factory=list` means "make a new empty list for each concept", so two concepts never share one.

**The final check.** `check_definitions_match_flags` runs after every box has passed. It can see the whole card, which `Field(...)` can't. It refuses two impossible situations:

| Situation | Why it's impossible |
|---|---|
| Contested, but fewer than 2 definitions | A disagreement needs two sides |
| Has a plain-English text, but no definition | An explanation with no source |

- `raise ValueError(...)` refuses the card. Pydantic turns it into a `ValidationError`.
- `return self` accepts it. Leaving this out is a classic mistake.
- `-> "Concept"` is in quotes because the class isn't finished yet while Python is reading its insides.
- **Why this way.** The rejected alternative is checking later, in merge. By then a broken concept could already have travelled through the app.
- **What it doesn't check.** Three definitions with `contested=False` is fine. Whether they *really* disagree is for merge to decide.

**`Person`: someone who matters**

```python
class Person(StrictModel):
    name: str = Field(min_length=1)
    why_they_matter: list[Claim] = Field(min_length=1)  # each reason carries its source
```

`list[Claim]` means that every item in the list must be a complete `Claim`: a statement, an address and a quote. On a list, `min_length=1` means "at least one item".

- **Why this way.** Version 1 had one text and a separate list of addresses. With three addresses, you couldn't tell which one supported what. Now each reason carries its own proof.

**`Link`: how two ideas are related**

```python
class Link(StrictModel):
    from_concept: str = Field(min_length=1)
    to_concept: str = Field(min_length=1)
    link_type: LinkType
    claim: Claim  # a relationship is a claim, so it must carry its source

    @model_validator(mode="after")
    def check_not_a_self_link(self) -> "Link":
        if self.from_concept == self.to_concept:
            raise ValueError("a link cannot point from a concept to itself")
        return self
```

- `claim: Claim` puts a whole claim card inside. "A brake is part of a bicycle" is itself a statement, so it needs evidence like any other.
- The final check refuses a link from an idea to itself.
- **Why this way.** Concepts are mentioned by name, not stored inside. That keeps links small.
- **Trap.** Names are compared exactly, so "Brake" and "brake" count as different. Tidying names is merge's job.

**`FieldSummary`: the field in a nutshell**

```python
class FieldSummary(StrictModel):
    text: str = Field(min_length=1)
    core_concepts: list[str] = Field(min_length=1)
```

The summary is written *from* the core concepts, so it has to list at least one. Whether each name is a real concept isn't checked here.

### Putting it together

A link with two problems, in two different places:

```python
from MindMap.schema import Link

Link.model_validate({
    "from_concept": "brake",
    "to_concept": "bicycle",
    "link_type": "is_part_of",
    "colour": "red",
    "claim": {
        "statement": "A brake is part of a bicycle.",
        "source_url": "https://example.org/bicycle-overview",
        "excerpt": "",
    },
})
```
```text
2 validation errors for Link
claim.excerpt
  String should have at least 1 character [type=string_too_short, input_value='', input_type=str]
colour
  Extra inputs are not permitted [type=extra_forbidden, input_value='red', input_type=str]
```

`claim.excerpt` was caught inside the nested card. `colour` was caught by `StrictModel`. The self-link check never ran, because it waits until every box has passed.

### What the schema does *not* check

- That a web page exists.
- That a quote is really on the page.
- That two definitions really differ.
- That a concept named in a link exists.

Each of these belongs to a later stage. The schema checks *shape*, not truth.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest tests/test_schema.py -q
```

```bash
.venv/bin/python -m ruff check src/MindMap/schema.py
```

To try the code by hand, start Python like this:

```bash
PYTHONPATH=src .venv/bin/python
```

Predict first (optional), after `from MindMap.schema import Concept, Source`:

1. What does `print(Concept(name="wheel"))` show?
2. What does `Concept(name="wheel", contested=True)` complain about? Does it name a box?
3. What does `Source(title="x", url="ftp://a", trust_tier=3, source_type="article")` say?

Answers:

1. `name='wheel' other_names=[] ring=None importance=0.0 definitions=[] plain_english=None contested=False`
2. "a contested concept needs at least 2 definitions". It names no box, because the problem is with the whole card.
3. It names `url`, and says the text should match the pattern.

## 4. Experiment (optional)

The schema is frozen, so put each change back afterwards.

1. Change `MAX_TRUST_TIER` to `5` and run the tests. How many fail?
2. Remove `extra="forbid"` by changing it to `extra="ignore"`. Which test fails?
3. Change `ring: Ring | None = None` to `ring: Ring`. Which test fails, and why?

Answers:

1. One: `test_lowest_and_highest_trust_tiers_are_accepted`, when it tries tier 7. The tests for tiers 0 and 8 still pass, because both are still refused. Until 2026-12-21 this test didn't exist, and this mistake went unnoticed. That's why it was added.
2. One: `test_unknown_field_is_rejected`. The extra box is quietly dropped again.
3. One: `test_concept_defaults_for_a_bare_concept`. A concept with only a name is now refused, because `ring` is missing.

## 5. Explain-back checklist

- [ ] I can say which boxes in `Concept` are required, and why so few.
- [ ] I can explain why `class Ring(str, Enum)` has two parents.
- [ ] I can explain why `WebAddress` is defined once.
- [ ] I can explain why the two `Concept` rules can't be written with `Field(...)`.
- [ ] I can explain why the type is written `datetime.date`.
- [ ] I can name three things the schema does *not* check.

Docs: [models](https://pydantic.dev/docs/validation/latest/concepts/models/) · [fields](https://pydantic.dev/docs/validation/latest/concepts/fields/) · [validators](https://pydantic.dev/docs/validation/latest/concepts/validators/) · [settings](https://pydantic.dev/docs/validation/latest/concepts/config/) · [Python enums](https://docs.python.org/3/library/enum.html)
