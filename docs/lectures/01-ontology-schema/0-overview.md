# Lecture 01: The ontology schema

*Before this: [Walkthrough 02, agent guardrails](../../walkthroughs/02-agent-guardrails/0-overview.md) · After this: [Walkthrough 03, src/MindMap/schema.py](../../walkthroughs/03-schema/0-overview.md) · [Reading guide](../../README.md)*

Standard: `docs/lecture-standard.md`. Read lecture 00 first. Plan for 3 to 5 hours of reading, notes and building.

**Where things stand:** `schema.py` is written, all 38 tests pass, and version 1 was frozen on 2026-12-21. Version 2 followed on 2026-12-27: definitions and people now keep the quote that proves them (see 5.15). So read this lecture as the explanation of *why* that file looks the way it does. For more on Pydantic alone, see `docs/pydantic-explained.md`.

Every example was run on Pydantic 2.14.4, and its real output is shown. Long error messages also end with a help link, which is left out. The examples build on each other, so use one Python session from top to bottom.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is an error.

## 1. Where this fits

```mermaid
flowchart TD
    schema["<b>schema.py</b><br/>the shape of every record"]:::good
    schema -.->|checks| tools["Search, fetch, read, extract"]:::work
    schema -.->|checks| pipe["Verify, merge, graph, rank, explain"]:::work
    tools --> pipe
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

- **This section:** `src/MindMap/schema.py`, which describes every kind of record the app passes around.
- **Why now:** every later stage uses these shapes. Decide them once, test them, then build on them.
- **The checks:** `tests/test_schema.py` (38 tests), with toy data in `fixtures/toy/`.

## 2. What you'll be able to explain afterward

1. The difference between a taxonomy, an ontology and a knowledge graph, and which one this app produces.
2. What validation does, and why it happens "at the boundary".
3. For every rule in the schema, which Pydantic feature enforces it and which principle it protects.
4. Why `contested`, `ring` and `plain_english` are shaped the way they are.
5. How to read a failing test and find the rule it protects.
6. Why we freeze the schema, and what changing it later would cost.

## 3. The whole idea in one minute

A family keeps its recipes in a **box of cards**. At first everyone writes them their own way. One card says "20 mins", another says "a while". One has no ingredients. One says "ingrediants", so nobody finds it when searching for "ingredients".

So they print **blank cards with labelled boxes and rules**: a name (required), minutes (a whole number, 1 to 600), difficulty (easy, medium or hard), and at least one ingredient. A card that breaks a rule doesn't go in the box.

```mermaid
flowchart TD
    raw["Someone writes a recipe"]:::input --> card{"Does it follow the<br/>printed card's rules?"}:::work
    card -->|yes| box["Into the box"]:::good
    card -->|no| back["Handed back, with<br/>the problem marked"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**The schema is our set of printed cards.** This lecture builds a recipe card one rule at a time, and shows where each rule appears in MindMapper.

| On the recipe card | In the code | Section |
|---|---|---|
| The printed card | A Pydantic **model** | 5.6 |
| "20" written as text is read as 20 | **Lax mode** | 5.6b |
| "1 to 600 minutes" | A **constraint** | 5.7 |
| "Notes (optional)" | A **default** | 5.8 |
| "Easy, medium or hard" | An **enum** | 5.9 |
| A list of smaller ingredient cards | A **nested model** | 5.10 |
| "Don't add your own boxes" | `extra="forbid"` | 5.11 |
| "If it's marked vegetarian, no meat" | A **cross-field rule** | 5.12 |

**The problem it solves.** Suppose stage 4 builds `{"name": "brake", "defintions": [...]}`. Did you spot the typo? Python doesn't. Three stages later, the explain stage asks for `definitions`, finds nothing, and writes "no definition available" for a concept that had five. The mistake is in stage 4, but you go hunting in stage 7. With a schema, stage 4 stops with a message naming the bad field.

## 4. Prerequisites and words to know

- Lecture 00, sections 5.1 to 5.4 and 5.12.
- Python type hints (`int`, `str | None`, `list[str]`) and basic classes.
- The environment in `.venv` (see README, "One-time setup").

## 5. Concepts

There are three groups: the ideas behind the schema, the Pydantic tools it uses, and the habits that keep it trustworthy.

### Group A: the ideas

#### 5.1 Taxonomy

**In plain English.** A taxonomy is a family tree of categories. Pick anything on it, and you can say it "is a kind of" the thing above.

**The technical term.** **Taxonomy**: a tree in which the only relationship is "is a kind of".

**Worked example.**

```mermaid
flowchart TD
    tool["Kitchen tool"]:::input --> cut["Cutting tool"]:::work
    tool --> heat["Heating tool"]:::work
    cut --> knife["Knife"]:::good
    cut --> scissors["Scissors"]:::good
    heat --> kettle["Kettle"]:::good
    heat --> toaster["Toaster"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

A knife is a kind of cutting tool. But where would you write "a knife is *used for* cutting bread"? You can't. The tree has no way to say it.

**In this project.** "Is a kind of" is one of our four link types. We need the others too.

#### 5.2 Ontology

**In plain English.** An ontology is a rulebook. It says which **kinds of things** exist, and which **kinds of relationships** can join them. It doesn't contain any facts. It says what a fact is allowed to look like.

**The technical term.** **Ontology**: a formal description of the allowed types of things and relationships. A taxonomy has one relationship; an ontology can have many.

**Worked example.** A rulebook for a library:

```mermaid
flowchart TD
    book["Book"]:::input -->|written by| author["Author"]:::input
    book -->|held at| branch["Library branch"]:::input
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

It could also include a rule, such as "every book has at least one author". It names no actual book.

**In this project.** Ideas are joined by exactly four relationships: *is a kind of*, *is part of*, *is used for* and *is related to*.

#### 5.3 Knowledge graph

**In plain English.** If the ontology is the rulebook, the knowledge graph is the real map drawn by following it, with real books and real authors.

**The technical term.** **Knowledge graph**: facts stored as **nodes** (things) joined by **edges** (relationships).

**Worked example.** The same library, now filled in:

```mermaid
flowchart TD
    moby["Moby-Dick"]:::good -->|written by| melville["H. Melville"]:::good
    moby -->|held at| north["North Branch"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Compare the last two pictures. They have the same shape, but one says "Book" and the other says "Moby-Dick".

| | Taxonomy | Ontology | Knowledge graph |
|---|---|---|---|
| It is | A family tree of kinds | A rulebook | The filled-in map |
| Relationships | Only "is a kind of" | Whichever you allow | Real ones, following the rules |
| In this project | One link type | `schema.py` | `graph.json`, made by each run |

**Trap: "ontology and knowledge graph are the same."** One is the blank form. The other is the completed form.

#### 5.4 Schema

**In plain English.** The schema is the rulebook written in code, so a program can apply it.

**The technical term.** **Schema**, or **data model**: the exact fields a record has, their types, and their rules. Python's type hints only *describe*. A schema *enforces*.

**Worked example.** The recipe card from section 3 is a schema: a name, minutes, difficulty and ingredients, each with its rule. A card with 0 minutes is refused, and the message names `minutes`.

**In this project.** `schema.py` is the only place that says what valid data looks like.

#### 5.5 Validation at the boundary

**In plain English.** Check tickets at the door, not in the middle of the dance floor. The sooner you catch a problem, the closer you are to its cause.

**The technical term.** **Validation** means checking data against rules. A **boundary** is a place where data moves from one part to another. Stopping at the first sign of trouble is called **failing fast**. (*Testing* is different: it checks your code using examples. Validation checks real data as it arrives.)

**Worked example.** Someone saves a trip that ends before it starts. Checked at the door, you hear about it right away. Unchecked, a report weeks later shows a trip of minus six days, and you have no idea why.

**In this project.** This is principle 3. Every stage builds schema objects, so every handover is checked.

### Group B: the Pydantic tools

#### 5.6 A Pydantic model

**In plain English.** A model is the printed card. You list the boxes, and Pydantic does the checking.

**The technical term.** A **model** is a class that inherits from `BaseModel`. Creating an object from it runs the checks.

**Worked example.** The simplest recipe card:

```python
from pydantic import BaseModel

class Recipe(BaseModel):
    name: str
    minutes: int

pancakes = Recipe(name="Pancakes", minutes=20)
print(pancakes)
print(pancakes.minutes)
```
```text
name='Pancakes' minutes=20
20
```

- `class Recipe(BaseModel):` prints a new kind of card.
- `name: str` and `minutes: int` are its boxes.
- `Recipe(name=..., minutes=...)` fills one in. The checking happens on this line.

**In this project.** Every record in `schema.py` works this way.

#### 5.6b Converting as well as checking

**In plain English.** If someone writes "20" as text, Pydantic reads it as the number 20. If they write "a while", it refuses.

**The technical term.** Turning text into the right type is **parsing**. Checking the result is **validating**. Pydantic's default, **lax mode**, does both.

**Worked example.**

```python
print(Recipe(name="Pancakes", minutes="20").minutes + 5)
Recipe(name="Pancakes", minutes="a while")
```
```text
25
1 validation error for Recipe
minutes
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='a while', input_type=str]
```

**In this project.** JSON has no date type, so `"2024-05-01"` arrives as text and becomes a real date. The test `test_source_date_is_parsed_to_a_date` relies on this.

#### 5.7 Constraints

**In plain English.** "A whole number" still allows minus 5 minutes. A constraint adds the limit.

**The technical term.** **Constraints** go inside `Field(...)`: `ge` and `le` for numbers ("greater or equal", "less or equal"), `min_length` for text and lists, and `pattern` for the form that text must take.

**Worked example.** The card grows:

```python
from pydantic import Field

class Recipe(BaseModel):
    name: str = Field(min_length=1)
    minutes: int = Field(ge=1, le=600)
    ingredients: list[str] = Field(min_length=1)

Recipe(name="", minutes=0, ingredients=[])
```
```text
3 validation errors for Recipe
name
  String should have at least 1 character [type=string_too_short, input_value='', input_type=str]
minutes
  Input should be greater than or equal to 1 [type=greater_than_equal, input_value=0, input_type=int]
ingredients
  List should have at least 1 item after validation, not 0 [type=too_short, input_value=[], input_type=list]
```

Both ends are allowed, so 1 and 600 pass, while 0 and 601 fail. That's why good tests try the values *just outside* the limits.

**In this project.** Trust tier 1 to 7, importance 0 to 1, no empty claims, and at least one source for each person.

#### 5.8 Optional fields and defaults

**In plain English.** Some boxes can be left blank. Some fill themselves in with a usual answer. Deciding which is a real design choice: if you demand an answer too early, nobody can hand in the card.

**The technical term.** A **default** is the value used when a field is skipped. A field with no default is **required**.

**Worked example.**

```python
class Recipe(BaseModel):
    name: str
    vegetarian: bool = False
    notes: str | None = None

print(Recipe(name="Soup"))
Recipe()
```
```text
name='Soup' vegetarian=False notes=None
1 validation error for Recipe
name
  Field required [type=missing, input_value={}, input_type=dict]
```

`str | None = None` has two parts. `str | None` means "text or nothing is allowed". `= None` means "if skipped, use nothing". Only the second part makes the field skippable.

**In this project.** Think about *when* each fact becomes known:

```mermaid
flowchart TD
    e["<b>Extract</b> creates the concept<br/>name known, ring unknown"]:::work --> c["Concept(name='wheel')<br/>ring = None"]:::input
    c --> r["<b>Rank</b> runs later<br/>and fills in the ring"]:::work --> d["ring = core"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

If `ring` were required, extract couldn't create a concept at all.

#### 5.9 Enums

**In plain English.** An enum is a drop-down list. Nobody can write "Easy", "easy " and "EZ" for the same thing.

**The technical term.** An **enum** (short for enumeration) is a fixed set of allowed values. It isn't a model. A model is a whole card; an enum is the list of answers for one box on it.

**Worked example.**

```python
from enum import Enum

class Difficulty(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class Recipe(BaseModel):
    name: str
    difficulty: Difficulty

print(Recipe(name="Soup", difficulty="easy").difficulty.value)
Recipe(name="Soup", difficulty="tricky")
```
```text
easy
1 validation error for Recipe
difficulty
  Input should be 'easy', 'medium' or 'hard' [type=enum, input_value='tricky', input_type=str]
```

The error even lists the allowed answers. `(str, Enum)` makes each choice real text as well, so it saves neatly to JSON.

**In this project.** `Ring`, `SourceType` and `LinkType`.

#### 5.10 Cards inside cards

**In plain English.** A recipe card can hold a stack of smaller ingredient cards. Each one is checked too.

**The technical term.** Using one model as a field of another gives you **nested models**.

**Worked example.**

```python
class Ingredient(BaseModel):
    name: str
    grams: int

class Recipe(BaseModel):
    name: str
    ingredients: list[Ingredient]

Recipe(name="Soup", ingredients=[{"name": "carrot", "grams": "some"}])
```
```text
1 validation error for Recipe
ingredients.0.grams
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='some', input_type=str]
```

`ingredients.0.grams` is an address: in the ingredients, the first one (Python counts from 0), the `grams` box.

**In this project.**

```mermaid
flowchart TD
    concept["<b>Concept</b>"]:::input -->|a list of| def["Definition"]:::work
    concept -->|maybe one| plain["PlainEnglish"]:::work
    link["<b>Link</b>"]:::input -->|exactly one| claim["Claim"]:::work
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

### Group C: keeping it trustworthy

#### 5.11 Extra fields: the typo catcher

**In plain English.** By default, if someone adds a box you didn't print, Pydantic throws it away without a word. If that box was a typo, real information has just vanished.

**The technical term.** `ConfigDict(extra="forbid")` makes unknown fields an error. The default is `"ignore"`.

**Worked example.** The same mistake, twice:

```python
from pydantic import ConfigDict

class Relaxed(BaseModel):
    name: str
    notes: str | None = None

class Careful(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    notes: str | None = None

print(Relaxed(name="Soup", noets="add salt"))
Careful(name="Soup", noets="add salt")
```
```text
name='Soup' notes=None
1 validation error for Careful
noets
  Extra inputs are not permitted [type=extra_forbidden, input_value='add salt', input_type=str]
```

The relaxed card lost the salt and said nothing.

**In this project.** Every model forbids extras. This is what catches the "defintions" typo from section 3.

#### 5.12 Rules about two boxes at once

**In plain English.** A return date can't come before the departure date. Neither box can check that alone. Someone has to look at both.

**The technical term.** A **model validator** with `mode="after"` is your own function. Pydantic runs it once every field has passed its own check.

**Worked example.** A travel diary shows this best:

```python
import datetime as dt
from pydantic import model_validator

class Trip(BaseModel):
    place: str
    start: dt.date
    end: dt.date

    @model_validator(mode="after")
    def end_not_before_start(self):
        if self.end < self.start:
            raise ValueError("end must not be before start")
        return self

print(Trip(place="Lisbon", start="2025-06-01", end="2025-06-08").end)
Trip(place="Lisbon", start="2025-06-08", end="2025-06-01")
```
```text
2025-06-08
1 validation error for Trip
  Value error, end must not be before start [type=value_error, input_value={'place': 'Lisbon', 'star...8', 'end': '2025-06-01'}, input_type=dict]
```

- `raise ValueError(...)` refuses the card and says why.
- `return self` accepts it. Forgetting this line is a classic mistake.

**In this project.** There are three such rules:

| Rule | Why |
|---|---|
| A contested concept needs at least 2 definitions | You can't have a disagreement with only one side |
| A plain-English text needs at least 1 definition | No explanation without a source |
| A link can't join a concept to itself | "A brake is part of a brake" says nothing |

**What the schema does not decide:** whether two definitions *really* differ. That takes judgement, so it belongs to the merge stage (section 05).

#### 5.13 Saving and loading: the round trip

**In plain English.** Put a card in an envelope, take it out again, and it should be the same card.

**The technical term.** Turning an object into text is **serialising**. Turning it back is **deserialising**. Doing both and comparing is a **round trip**.

**Worked example.**

```python
soup = Recipe(name="Soup", ingredients=[{"name": "carrot", "grams": 200}])
text = soup.model_dump_json()
print(text)
print(Recipe.model_validate_json(text) == soup)
```
```text
{"name":"Soup","ingredients":[{"name":"carrot","grams":200}]}
True
```

**In this project.** Every run is saved and may be replayed (principles 1 and 8). `test_valid_fixture_loads_and_round_trips` checks this eight times.

**Trap: "passing the round trip means the schema is strict."** Even a card with *no boxes at all* passes. It shows only that saving and loading agree with each other.

#### 5.14 The name trap

**In plain English.** If you label a box "date" and its contents are also called "date", Python gets confused about which one you mean.

**The technical term.** This is a **naming collision**. Inside the class, the field's name hides the type's name.

**Worked example.**

```python
from datetime import date

try:
    class Bad(BaseModel):
        date: date | None = None
except TypeError as error:
    print(error)
```
```text
unsupported operand type(s) for |: 'NoneType' and 'NoneType'
```

Python first sets `date` to `None`, then reads the type `date | None`, and finds `None | None`. The cure is to reach the type through its module: `import datetime`, then `datetime.date`.

**In this project.** `Source` has a field called `date`, so `schema.py` writes `date: datetime.date | None = None`.

#### 5.15 Freezing the schema

**In plain English.** Once hundreds of cards are printed and filled in, changing the design is expensive. So at some point you say: "this is version 1." You can still change it, but only with a reason and a dated note.

**The technical term.** This is **schema versioning**. Our change log is `DECISIONS.md`.

**Worked example.** You want to add `author` to `Source`:

| Change | What happens to last week's saved runs |
|---|---|
| Add it as optional, with a default | They still load |
| Add it as required | They all fail: `author` is missing |

**In this project.** Version 1 was frozen on 2026-12-21.

Version 2 came on 2026-12-27, and it's a real example of the second row in the table. When we planned section 05, we noticed that a `Definition` had no box for its quote. We would have checked the quote and then lost it. So `excerpt` was added as a *required* box, and `Person` now holds a list of `Claim`s instead of one text and a list of addresses. Anything saved in the old form no longer loads. That was fine, because no real run had been saved yet. A year later, it would have hurt.

## 6. How the pros do it: design options

| Option | Good | Bad |
|---|---|---|
| Plain dictionaries | No setup | No safety. Breaks principle 3 |
| Python's `dataclasses` | Built in, tidy | Doesn't check values or read JSON |
| **Pydantic models** (chosen) | Checks, JSON in and out, nesting, clear errors | One library to learn |

Two smaller choices are worth understanding:

- **Should `ring` be required or optional?** Optional, because extract runs before rank (5.8).
- **Should `contested` be worked out or stored?** Stored. Merge decides it and records the decision. The schema only prevents the impossible case: contested with fewer than two definitions.

## 7. The spec

**File:** `src/MindMap/schema.py`. The tests import these names exactly: `Ring`, `SourceType`, `LinkType`, `Source`, `Definition`, `Claim`, `Concept`, `Person`, `Link`, `FieldSummary`. There is also `PlainEnglish`, used inside `Concept`.

**Rules for every model:** unknown fields are refused, required text can't be empty, dates become real dates, and trust tiers are whole numbers from 1 to 7.

**The three enums:**

| Enum | Allowed values |
|---|---|
| `Ring` | `core`, `inner`, `outer` |
| `SourceType` | `reference`, `glossary`, `article`, `paper`, `dataset` |
| `LinkType` | `is_a_kind_of`, `is_part_of`, `is_used_for`, `is_related_to` |

**The models, and why each rule exists:**

| Model | Required | Can be skipped (default) | Extra rules | Why |
|---|---|---|---|---|
| `Source` | `title`, `url`, `trust_tier`, `source_type` | `date` (None) | url starts with http:// or https:// | A source needs a real web address; many pages have no date |
| `Definition` | `text`, `excerpt`, `source_url`, `trust_tier` | `said_by`, `said_on` (None) | Same url rule | Every definition belongs to a source, and shows its proof |
| `PlainEnglish` | `text` | `readability_score` (None) | | The score is worked out later |
| `Claim` | `statement`, `source_url`, `excerpt` | | Same url rule; none may be empty | Principle 7 |
| `Concept` | `name` | `other_names`, `definitions` (empty lists), `ring`, `plain_english` (None), `importance` (0.0), `contested` (False) | importance 0 to 1; the two cross-field rules in 5.12 | Extract creates it before rank fills it in |
| `Person` | `name`, `why_they_matter` (a list of `Claim`s) | | At least one claim | No claim about a person without a source and a quote |
| `Link` | `from_concept`, `to_concept`, `link_type`, `claim` | | Can't join a concept to itself | A relationship is a claim too |
| `FieldSummary` | `text`, `core_concepts` | | At least one core concept | It is written from the core concepts |

**What failure looks like:** a `ValidationError` naming the field. Never a wrong value quietly accepted.

**Not the schema's job:** deciding whether definitions differ, choosing rings, fetching pages, or checking that an excerpt is really on a page.

**Which test protects which rule:**

| Tests | Rule |
|---|---|
| `test_ring_values`, `test_link_types_are_exactly_four`, `test_source_types` | Enums hold exactly the allowed values |
| `test_valid_fixture_loads_and_round_trips` (8 cases) | Good examples load and survive saving |
| `test_concept_defaults_for_a_bare_concept` | Defaults (5.8) |
| `test_concept_ring_must_be_a_known_ring` | `ring` is a `Ring` |
| `test_importance_must_be_between_0_and_1` (2 cases) | Importance 0 to 1 |
| `test_empty_name_rejected` | Names aren't empty |
| `test_contested_needs_at_least_two_definitions` | Cross-field rule 1 |
| `test_plain_english_needs_a_sourced_definition` | Cross-field rule 2 |
| `test_unknown_field_is_rejected` | `extra="forbid"` |
| `test_trust_tier_range_on_definition`, `test_trust_tier_range_on_source` (2 cases each) | Tiers outside 1 to 7 are refused |
| `test_lowest_and_highest_trust_tiers_are_accepted` (2 cases) | Tiers 1 and 7 are allowed |
| `test_definition_without_source_url_rejected`, `test_definition_without_excerpt_rejected` | Required fields |
| `test_source_url_must_be_http_or_https`, `test_source_type_must_be_known` | URL pattern; enum |
| `test_source_date_is_parsed_to_a_date` | Dates are parsed |
| `test_claim_needs_all_three_parts_non_empty` (3 cases) | Principle 7 |
| `test_person_needs_at_least_one_sourced_reason`, `test_link_carries_a_claim` | Sources are required |
| `test_link_type_must_be_one_of_four`, `test_link_cannot_point_at_itself` | Enum; cross-field rule 3 |
| `test_field_summary_needs_core_concepts` | The list isn't empty |

**How it was built up.** If you ever rebuild it for practice, these stages show each rule making its own tests pass:

| Stage | What you add | Failed | Passed |
|---|---|---|---|
| 0 | Nothing | Import error, no tests run | |
| A | The three enums, and all eight models left empty | 27 | 11 |
| B | Fields and types | 17 | 21 |
| C | Constraints | 4 | 34 |
| D | `extra="forbid"` | 3 | 35 |
| E | The three cross-field rules | 0 | 38 |

**A lesson from stage A.** Empty models pass 11 tests, including all 8 round trips. A card with no boxes loses nothing that it noticed. Always ask what a passing test really *proves*.

## 8. Predict first (optional)

*Optional. Skip freely, or just ask in chat.*
Write answers before reading section 16.
1. Imagine `schema.py` is still empty and you run `pytest tests/test_schema.py`. What do you see, and why do no tests run?
2. With stage A done (empty models), roughly how many tests pass, and which ones? Why those?
3. `Concept(name="wheel", contested=True)`: valid before stage E? After?
4. A JSON file has `"trust_tier": "2"` (text, not a number). Does a default Pydantic model accept it? What if it said `"two"`?
5. If `Link.link_type` accepted any text, which later stage would be hurt first, and how would you notice?
6. You add `Source.author` as a *required* field after freezing. What happens to a saved run from last week?

## 9. Optional exercises

*Optional. Skip freely. The lecture, your own notes, follow-up questions in chat, and building are the main path. Do these only if you want extra practice.*
Use an interactive Python session (run `.venv/bin/python` from the project folder) for the first four; nothing needs saving. Each exercise's answers are in section 16.

### Exercise 1: Predict the recipe checker
- **Practises:** 5.6, 5.6b, 5.7, 5.9, 5.11.
- **Time and tools:** 25 minutes. A Python session and the `Recipe` model below.
- **Goal:** predict validation results from reading a model, then check yourself.
- **Worked example first.** Model: `class Pet(BaseModel): name: str = Field(min_length=1); age: int = Field(ge=0)`. Input `Pet(name="Rex", age=3)` → valid. Input `Pet(name="", age=3)` → invalid, `name` too short. Input `Pet(name="Rex", age=-1)` → invalid, `age` less than 0. Input `Pet(name="Rex", age="3")` → **valid** (lax mode turns `"3"` into 3).
- **Your task:** type this model into your session:
```python
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field

class Difficulty(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class Recipe(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    minutes: int = Field(ge=1, le=600)
    difficulty: Difficulty
    ingredients: list[str] = Field(min_length=1)
    vegetarian: bool = False
    notes: str | None = None
```
  For each row, **write VALID or INVALID before running it**, then run `Recipe(**row)` and compare. For invalid rows also write which field the error names.

| # | name | minutes | difficulty | ingredients | extra |
|---|---|---|---|---|---|
| a | "Pancakes" | 20 | "easy" | ["flour","milk","egg"] | |
| b | "" | 20 | "easy" | ["egg"] | |
| c | "Toast" | 0 | "easy" | ["bread"] | |
| d | "Toast" | 600 | "easy" | ["bread"] | |
| e | "Toast" | 20 | "tricky" | ["bread"] | |
| f | "Toast" | 20 | "easy" | [] | |
| g | "Toast" | 20 | "easy" | ["bread"] | serves=4 |
| h | "Toast" | "20" | "easy" | ["bread"] | |
| i | "Toast" | "abc" | "easy" | ["bread"] | |
| j | "Toast" | 20 | Difficulty.hard | ["bread"] | |

- **What "done" looks like:** a 10-row table of your predictions and results; every mismatch explained in one sentence.
- **Stuck?** Rung 1: *Which line of the model would reject this row?* Rung 2: rows h and i differ in only one way; recall 5.6b.

### Exercise 2: Write your own model
- **Practises:** 5.6 to 5.9, 5.11.
- **Time and tools:** 30 minutes. A Python session.
- **Goal:** turn a written spec into a model without looking at the lecture code.
- **Worked example first.** Spec: "A `Pet` has a required name (not empty), an age (whole number, 0 or more), a species chosen from dog, cat or fish, and an optional nickname." Model:
```python
class Species(str, Enum):
    dog = "dog"
    cat = "cat"
    fish = "fish"

class Pet(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    age: int = Field(ge=0)
    species: Species
    nickname: str | None = None
```
- **Your task:** write a `Book` model from this spec: *a library `Book` has a required `title` (not empty), a `shelf` chosen from `fiction` or `non_fiction`, a `pages` count (whole number, 1 to 2000), a list of `authors` (at least one name), and an optional `isbn` (text). Unknown fields are rejected.*
  Then test it with these inputs, predicting each first:

| # | Input | Expected |
|---|---|---|
| a | `Book(title="Moby-Dick", shelf="fiction", pages=635, authors=["H. Melville"])` | valid |
| b | same but `pages=0` | invalid (`pages`) |
| c | same but `pages=2001` | invalid (`pages`) |
| d | same but `authors=[]` | invalid (`authors`) |
| e | same but `shelf="poetry"` | invalid (`shelf`) |
| f | same but add `isbn="123"` | valid |
| g | same but add `publisher="X"` | invalid (extra field) |
| h | same but `titel="Moby-Dick"` in place of `title` | invalid: two errors (`title` missing, `titel` extra) |

- **What "done" looks like:** all eight rows behave as the Expected column says.
- **Stuck?** Rung 1: *Which lecture subsection covers the rule you're stuck on (list length? enum? extras)?* Rung 2: copy the shape of the worked `Pet` and change one thing at a time.

### Exercise 3: A cross-field rule
- **Practises:** 5.12, 5.5, 5.14.
- **Time and tools:** 30 minutes.
- **Goal:** write a rule involving two fields.
- **Worked example first.** The `Trip` model in 5.12.
- **Your task:** write a `Loan` model: `book_title` (not empty), `borrower` (not empty), `returned` (bool, default False), `returned_on` (date or none, default none). Add the rule **if `returned` is True then `returned_on` must be given**. Then test:

| # | Input | Expected |
|---|---|---|
| a | `Loan(book_title="Dune", borrower="Sam")` | valid |
| b | `Loan(book_title="Dune", borrower="Sam", returned=True, returned_on="2025-03-02")` | valid; `returned_on` is a `date` object |
| c | `Loan(book_title="Dune", borrower="Sam", returned=True)` | invalid; your error message appears |
| d | `Loan(book_title="Dune", borrower="Sam", returned_on="2025-03-02")` | decide (see answer key) |

  Bonus: spell the field `date: date | None = None` once to see the collision error from 5.14, then fix it with `import datetime as dt`.
- **What "done" looks like:** rows a to c behave as shown, and you can say what you chose for d and why.
- **Stuck?** Rung 1: *In 5.12, which line decides whether the rule applies?* Rung 2: remember to `return self`.

### Exercise 4: Errors, round trips, and what a test proves
- **Practises:** 5.10, 5.13, 5.7.
- **Time and tools:** 30 minutes.
- **Goal:** read an error message and understand the limits of a round-trip test.
- **Worked example first.** Using `Recipe` from exercise 1, `Recipe(name="", minutes=0, difficulty="easy", ingredients=["x"])` reports **two** errors (`name` too short, `minutes` too small). Pydantic reports every problem it finds, not just the first.
- **Your task:**
  1. Using your `Book`, build one with **two** problems. Run it in a `try/except ValidationError as e:` and print `e.errors()`. How many errors, and what are the `loc` values?
  2. Dump a valid `Book` with `.model_dump_json()` and load it back with `Book.model_validate_json(...)`. Check `==`.
  3. Now make an *empty* model `class Blank(BaseModel): pass`. Round-trip `Blank.model_validate({"title": "x"})` the same way. Does it pass? What does that tell you about the round-trip test?
  4. Nested: define `Loan2` with a field `book: Book`. Build one with a bad `pages` inside `book`. Where does the error say the problem is (`loc`)?
- **What "done" looks like:** your answers to the four questions, in a sentence each.
- **Stuck?** Rung 1: *What does `e.errors()` return: a list or a single item?* Rung 2: for step 3, check whether `Blank` complains about the unknown key.

### Exercise 5: Read the contract
- **Practises:** section 7 (the test-to-rule table), 5.2, 5.12.
- **Time and tools:** 20 minutes. Open `tests/test_schema.py`.
- **Goal:** read tests as a specification before you write code.
- **Worked example first.** `test_trust_tier_range_on_source` runs with `bad` set to 0 and then 8. Each time it builds a Source from the valid fixture but with that tier, and expects a `ValidationError`. Rule protected: tier must be 1 to 7. Why 0 and 8 and not 100? They're just outside the allowed range, where off-by-one mistakes hide.
- **Your task:** for each of these five tests, write: (1) what it starts from, (2) the one change it makes, (3) the rule it protects, (4) the Pydantic feature you'd use. Tests: `test_empty_name_rejected`, `test_unknown_field_is_rejected`, `test_contested_needs_at_least_two_definitions`, `test_link_cannot_point_at_itself`, `test_person_needs_at_least_one_sourced_reason`.
- **What "done" looks like:** a five-row table. Compare with section 16.
- **Stuck?** Rung 1: *Open `fixtures/toy/concept_valid.json` and compare it with the data the test builds.* Rung 2: each test changes exactly one thing from a valid fixture.

## 10. Apply to the MindMap

`schema.py` is written and frozen, so this step is about being able to explain it.

1. Read [walkthrough 03](../../walkthroughs/03-schema/0-overview.md) with `src/MindMap/schema.py` open beside it.
2. Run the tests:

```bash
.venv/bin/python -m pytest tests/test_schema.py -q
```

3. Read each test's name aloud and say which rule it protects. Then check yourself against the table in section 7.
4. If you'd like to build it yourself for practice, say so. We'll do it in a scratch copy, one stage at a time, so the frozen file stays untouched.

## 11. Hint ladder (rungs 1 and 2)
- **Import errors, nothing runs:** (1) Which names does the test import and which exist? (2) Add empty models for the missing names first (stage A).
- **A date test fails with a strange `TypeError`:** (1) What is the field called and what is its type called? (2) They can't be the same word in the class body (5.14).
- **Contested or plain-English rule fails:** (1) Can one field's constraint see another field? (2) Look for something that runs after all fields are checked (5.12).
- **Unknown-field test fails:** (1) What does Pydantic do by default with unknown keys? (2) That's a model-level setting (5.11).
- **Round trip fails:** (1) How do enums and dates look inside JSON? (2) Print both objects and compare field by field.
- **Constraint seems ignored:** (1) Did you put `Field(...)` on the right field? (2) Remember `str | None` is a different case from `str`.

## 12. Pitfalls
- Same name for field and type (`date: date`): import the module instead, and write `datetime.date`.
- Forgetting `return self` in a model validator.
- Forgetting `extra="forbid"` on a model (check all eight).
- Using `list` defaults wrongly; write `[]` and trust Pydantic to copy, but know why.
- Putting a judgement call in the schema (e.g. "do these definitions differ?"). Keep the schema to facts that can be checked mechanically.
- Editing a test to turn it green. Instead, find what rule it protects.
- Believing a green round-trip test means the schema is strict (see stage A).

## 13. Explain-back checklist
Answer aloud, then tick in `PROGRESS.md`.
- [ ] Taxonomy, ontology, knowledge graph: define each and give one everyday example; say which one `schema.py` is.
- [ ] What is validation, why "at the boundary", and what is the difference between parsing and validating?
- [ ] For each of the 38 tests, which rule it protects (use the table only to check yourself).
- [ ] For each constraint in the spec, which Pydantic feature enforces it.
- [ ] Why is `ring` optional and `importance` defaulted?
- [ ] Why does `Link` carry a `Claim`, and why does `Person` need a source?
- [ ] Why is `contested` stored rather than computed, and what impossible state does the schema prevent?
- [ ] What breaks downstream if a stage emits `contested=True` with one definition, and how would you notice?
- [ ] What does lax mode accept that might surprise you?
- [ ] What would you need to update if you added a field after freezing v1?

## 14. Cheat sheet and glossary

| I want to... | Write |
|---|---|
| Describe a record | `class Recipe(BaseModel):` |
| Require a box | `name: str` |
| Let a box be skipped | `notes: str \| None = None` |
| Limit a number | `Field(ge=1, le=600)` |
| Forbid empty text or lists | `Field(min_length=1)` |
| Offer a fixed list of answers | `class Difficulty(str, Enum):` |
| Put cards inside a card | `ingredients: list[Ingredient]` |
| Refuse unknown boxes | `ConfigDict(extra="forbid")` |
| Compare two boxes | `@model_validator(mode="after")` |
| Save, then load | `x.model_dump_json()`, then `Recipe.model_validate_json(text)` |

- **Boundary:** the point where data moves between components.
- **Coercion:** converting a value to the expected type (`"20"` to `20`).
- **Constraint:** a rule on a field value (range, length, pattern).
- **Cross-field rule:** a rule involving more than one field.
- **Default:** value used when a field is not supplied.
- **Edge / node:** a connection / a thing in a graph.
- **Enum:** a closed list of allowed values.
- **Fail fast:** stop at the first sign of bad data.
- **Field:** one named box in a record.
- **Frozen (schema):** declared stable; changes need a log entry.
- **Knowledge graph:** real facts stored as nodes and edges.
- **Lax mode:** Pydantic's default, convert where sensible, then check.
- **Model:** a Pydantic class describing a record.
- **Nested model:** a model used as a field of another.
- **Ontology:** agreed kinds of things and relationships.
- **Optional:** may be absent (`None`).
- **Round trip:** save then load gives back the same object.
- **Schema:** the code description of valid data.
- **Serialise / deserialise:** object to text / text to object.
- **Taxonomy:** a tree of "is a kind of" categories.
- **Validation:** checking data against rules.

## 15. Further reading
Links returned HTTP 200 when checked on 2026-11-22 (Pydantic pages were also read by a helper; the others I didn't read in full).
- Pydantic models: https://pydantic.dev/docs/validation/latest/concepts/models/
- Pydantic fields and constraints: https://pydantic.dev/docs/validation/latest/concepts/fields/
- Pydantic validators: https://pydantic.dev/docs/validation/latest/concepts/validators/
- Pydantic standard types (enums, dates): https://pydantic.dev/docs/validation/latest/api/pydantic/standard_library_types/
- Wikipedia, Taxonomy: https://en.wikipedia.org/wiki/Taxonomy_(general)
- Wikipedia, Ontology (information science): https://en.wikipedia.org/wiki/Ontology_(information_science)
- Wikipedia, Knowledge graph: https://en.wikipedia.org/wiki/Knowledge_graph

## 16. Answer key

### Predict first (section 8)
1. `ImportError: cannot import name 'Claim' from 'MindMap.schema'`. The test file imports ten names at its top; an empty `schema.py` has none, so Python fails at the import before pytest can collect any test ("1 error during collection"). (`Claim` is reported first because it is the first imported name alphabetically.)
2. About **11**: the 3 enum tests and the 8 round-trip tests. An empty model ignores everything it's given, and losing nothing is all a round trip checks.
3. Before stage E: valid (nothing checks it). After: invalid, because the cross-field rule needs at least two definitions and there are none.
4. `"2"` is **accepted** and becomes `2` (lax mode). `"two"` is rejected (`int_parsing`).
5. The graph or viewer stage would be hurt first (it treats link types as a closed set, e.g. to style edges), and you'd notice weird or unstyled edges, or a crash far from the cause.
6. Loading it fails: the old saved data has no `author`, so the new required field is `missing`. Adding it as optional with a default would keep old runs loadable.

### Exercise 1
| # | Result | Reason |
|---|---|---|
| a | VALID | all fields fine |
| b | INVALID: `name` | empty text, `string_too_short` |
| c | INVALID: `minutes` | 0 is below 1 |
| d | VALID | 600 is the upper limit and is allowed |
| e | INVALID: `difficulty` | not in the enum |
| f | INVALID: `ingredients` | empty list, `too_short` |
| g | INVALID: `serves` | `extra_forbidden` |
| h | VALID | lax mode converts `"20"` to the number 20 |
| i | INVALID: `minutes` | `"abc"` can't be converted (`int_parsing`) |
| j | VALID | an enum member is accepted as is |

### Exercise 2
Rows a and f are valid; b, c, d, e, g are invalid (one error each); h gives two errors: `title` is missing and `titel` is an extra field. A model that matches:
```python
class Shelf(str, Enum):
    fiction = "fiction"
    non_fiction = "non_fiction"

class Book(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1)
    shelf: Shelf
    pages: int = Field(ge=1, le=2000)
    authors: list[str] = Field(min_length=1)
    isbn: str | None = None
```
(Compare shapes, not exact spelling.)

### Exercise 3
A model that matches:
```python
import datetime as dt

class Loan(BaseModel):
    book_title: str = Field(min_length=1)
    borrower: str = Field(min_length=1)
    returned: bool = False
    returned_on: dt.date | None = None

    @model_validator(mode="after")
    def returned_needs_date(self):
        if self.returned and self.returned_on is None:
            raise ValueError("returned loans need returned_on")
        return self
```
Row d (a return date but `returned=False`) is a design decision: the rule as written allows it (it only checks the one direction). You could forbid it too if you think it's an error. The point: write the rule you mean, and write a test for each direction. The `date: date` collision gives `TypeError: unsupported operand type(s) for |: 'NoneType' and 'NoneType'`.

### Exercise 4
1. Two errors, each with its own `loc`, for example `('title',)` and `('pages',)`; `e.errors()` returns a list of dictionaries with `type`, `loc` and `msg`.
2. `True`.
3. It passes. `Blank` ignores the unknown key, so nothing is lost on save/load. A round-trip test proves "no data is lost", not "the data is right".
4. `loc` is `('book', 'pages')`: the error names the path through the nested object.

### Exercise 5
| Test | Starts from | Changes | Rule | Pydantic feature |
|---|---|---|---|---|
| `test_empty_name_rejected` | `concept_valid.json` | `name` becomes `""` | name non-empty | `Field(min_length=1)` |
| `test_unknown_field_is_rejected` | `concept_valid.json` | adds `"colour": "red"` | no unknown fields | `ConfigDict(extra="forbid")` |
| `test_contested_needs_at_least_two_definitions` | `concept_valid.json` (one definition) | sets `contested` to true | contested needs two definitions | `@model_validator(mode="after")` |
| `test_link_cannot_point_at_itself` | `link_valid.json` | sets `to_concept` to "brake", the same as `from_concept` | from ≠ to | `@model_validator(mode="after")` |
| `test_person_needs_at_least_one_sourced_reason` | `person_valid.json` | `why_they_matter` becomes `[]` | at least one claim | `Field(min_length=1)` on the list |
