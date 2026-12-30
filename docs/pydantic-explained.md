# Pydantic, explained simply

A companion to lecture 01. That lecture introduced Pydantic alongside many other ideas; this guide covers only Pydantic, slowly, with one example that grows step by step. Read it top to bottom the first time. Later, use the cheat sheet in section 13.

Every example was run on Pydantic 2.14.4, the version in this project's `.venv`. Long error messages also end with a help link, which is left out here.

In the flowcharts, blue is data, purple is Pydantic at work, green is a good result and red is an error.

## 1. The whole idea in one minute

Imagine a library with a membership desk. To join, you fill in a form. A clerk reads it:

- "You wrote your age as text, but I can read it as a number. Fine."
- "You left the name blank. I can't accept this."

If the form is good, the clerk files a clean membership card. If not, you get the form back with every problem marked. **No card is made from a bad form.**

Pydantic is that clerk, for data in Python. You describe the form; Pydantic does the checking.

```mermaid
flowchart TD
    rules["<b>Your rules</b><br/>name: text<br/>age: whole number"]:::input
    data["<b>Messy data</b><br/>name: 'Ana'<br/>age: '34' (as text)"]:::input
    clerk{"<b>Pydantic</b><br/>checks the data<br/>against the rules"}:::work
    ok["<b>Clean object</b><br/>name = 'Ana'<br/>age = 34 (a number)"]:::good
    err["<b>ValidationError</b><br/>lists every problem found"]:::bad
    rules --> clerk
    data --> clerk
    clerk -->|fits the rules| ok
    clerk -->|breaks a rule| err
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The rest of this guide adds detail to that picture.

| At the library | In Pydantic | Technical name |
|---|---|---|
| The blank form | A class you write | **model** |
| One box on the form | One line in the class | **field** |
| What kind of answer the box takes | `str`, `int`, ... | **type** |
| Small print: "must be 0 to 120" | `Field(ge=0, le=120)` | **constraint** |
| The clerk's checking | Happens when you create the object | **validation** |
| The finished card | The object you get back | **instance** |
| The returned form with problems marked | An error | **`ValidationError`** |

## 2. The problem: Python does not check types

You can write types in ordinary Python. It looks like they are rules, but they are only notes for the reader.

```python
class PlainMember:
    def __init__(self, name: str, age: int):
        self.name = name
        self.age = age

member = PlainMember(name="Ana", age="banana")
print(member.age)
```
```text
banana
```

We said `age: int`, passed `"banana"`, and Python accepted it. The program breaks later, somewhere else, when it tries to do arithmetic with a banana.

These notes are called **type hints**. Python itself does not enforce them when the program runs. Pydantic reads the same hints and *does* enforce them.

```mermaid
flowchart TD
    subgraph without["Without Pydantic"]
        a1["Bad data arrives<br/><b>the real mistake</b>"]:::input --> a2["Step 1"]:::work --> a3["Step 2"]:::work --> a4["Crash in step 3<br/><b>where you notice it</b>"]:::bad
    end
    subgraph with["With Pydantic"]
        b1["Bad data arrives<br/><b>the real mistake</b>"]:::input --> b2["Stopped at once<br/><b>with a clear message</b>"]:::bad
    end
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

## 3. Your first model

**In plain English.** You write a class listing the boxes on the form. Adding `(BaseModel)` is what hires the clerk.

**The technical term.** A **model** is a class that inherits from Pydantic's `BaseModel`. "Inherits" means it gets all of `BaseModel`'s abilities for free, including checking.

**Example.**

```python
from pydantic import BaseModel

class Member(BaseModel):
    name: str
    age: int

ana = Member(name="Ana", age=34)
print(ana)
print(ana.age + 1)
```
```text
name='Ana' age=34
35
```

- `class Member(BaseModel):` starts a new form called Member.
- `name: str` is a box called "name" that takes text.
- `age: int` is a box called "age" that takes a whole number.
- `Member(name="Ana", age=34)` submits a filled-in form. **The checking happens on this line.**
- `ana.age` reads a box from the finished card.

You never wrote an `__init__` or an `if`. Pydantic built both from the two field lines.

**In this project.** Every class in `src/MindMap/schema.py` except the enums is a model: `Source`, `Claim`, `Concept` and so on.

### Two moments to keep apart

A lot of confusion comes from mixing these up:

```mermaid
flowchart TD
    subgraph one["Moment 1: designing the form (happens once)"]
        c1["Python reads<br/>class Member"]:::input --> c2["Pydantic builds<br/>a checker"]:::work
    end
    subgraph two["Moment 2: handing in a form (every time)"]
        d1["You write<br/>Member(name='Ana', age=34)"]:::input --> d2{"The checker<br/>runs"}:::work
        d2 -->|good| d3["Object"]:::good
        d2 -->|bad| d4["Error"]:::bad
    end
    c2 -.->|the same checker is used| d2
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

So `age: int` does not hold an age. It is an instruction: "when data arrives, this box must be a whole number."

## 4. What happens when data is bad

**In plain English.** The clerk does not stop at the first problem. They mark all of them, then hand the form back.

**The technical term.** Pydantic **raises a `ValidationError`**. "Raises" means the line stops and no object is created.

**Example.** The name is missing, and the age is nonsense:

```python
Member(age="banana")
```
```text
2 validation errors for Member
name
  Field required [type=missing, input_value={'age': 'banana'}, input_type=dict]
age
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='banana', input_type=str]
```

Every error has the same parts, so you can learn to read it once:

| Part of the message | What it tells you |
|---|---|
| `2 validation errors for Member` | How many problems, and in which model |
| `age` | **Where:** which field |
| `Input should be a valid integer...` | **What** is wrong, in words |
| `type=int_parsing` | A short code for this kind of problem |
| `input_value='banana'` | What you actually sent |
| `input_type=str` | What kind of thing that was |

Read **where** first, then **what**, then `input_value`. That is usually enough to find the bug.

If you want your program to carry on, catch the error:

```python
from pydantic import ValidationError

try:
    Member(age="banana")
except ValidationError as error:
    for problem in error.errors():
        print(problem["loc"], problem["type"])
```
```text
('name',) missing
('age',) int_parsing
```

`error.errors()` gives the same information as a list, which code can use.

**In this project.** The tests use `pytest.raises(ValidationError)`. That means: "this bad data *must* be refused, and if it gets through, the test fails."

## 5. It converts as well as checks

**In plain English.** If the meaning is clear, the clerk tidies your answer. Write "34" as text in the age box and they file the number 34. Write "banana" and they refuse, because there is no sensible number to file.

**The technical term.** Changing a value to the right type is called **coercion**. Pydantic's helpful default is called **lax mode**.

**Example.**

```python
ana = Member(name="Ana", age="34")
print(ana.age, type(ana.age))
```
```text
34 <class 'int'>
```

Text went in and a number came out. Each field goes through the same steps:

```mermaid
flowchart TD
    v["Value arrives<br/>'34' (as text)"]:::input
    q1{"Already the<br/>right type?"}:::work
    q2{"Can it be<br/>converted safely?"}:::work
    q3{"Does it obey the<br/>extra rules?"}:::work
    ok["Keep it: 34"]:::good
    err["Error"]:::bad
    v --> q1
    q1 -->|yes| q3
    q1 -->|no| q2
    q2 -->|yes, convert it| q3
    q2 -->|no| err
    q3 -->|yes| ok
    q3 -->|no| err
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

(This is a simplified picture, but it predicts the results well.)

"Safely" mostly means that no information is lost:

| Sent to `age: int` | Result | Why |
|---|---|---|
| `34` | `34` | Already right |
| `"34"` | `34` | Clearly a number |
| `34.0` | `34` | Nothing is lost |
| `34.5` | Error | The half would be lost |
| `"banana"` | Error | No number in it |
| `None` | Error | "Nothing" is not a number |
| `True` | `1` | A surprise. Python treats `True` as 1 |

It does not work in every direction. A number sent to a text field is **refused** by default, so `Member(name=5, age=34)` is an error.

**The key point:** Pydantic promises that what comes *out* fits your rules. It does not promise that what went *in* was already right.

You can turn conversion off with **strict mode**:

```python
Member.model_validate({"name": "Ana", "age": "34"}, strict=True)
```
```text
1 validation error for Member
age
  Input should be a valid integer [type=int_type, input_value='34', input_type=str]
```

**In this project.** We use lax mode. JSON has no date type, so dates arrive as text like `"2023-03-10"`, and Pydantic turns them into real dates. Careful: our base class is named `StrictModel`, but it is *not* strict mode. It is strict about unknown fields (section 8).

## 6. Required, optional, and defaults

This part trips up almost everyone, because there are **two separate questions**:

1. **May I skip this box?** Only if it has a default value.
2. **May I write "nothing" in this box?** Only if the type includes `None`.

`None` is Python's way of saying "nothing here". The `|` sign means "or", so `str | None` reads as "text or nothing".

| You write | May I skip it? | May it be `None`? | If skipped |
|---|---|---|---|
| `name: str` | No | No | Error |
| `nickname: str \| None` | **No** | Yes | Error |
| `branch: str = "Main"` | Yes | No | `"Main"` |
| `email: str \| None = None` | Yes | Yes | `None` |

**Example.** All four, with every box left blank:

```python
class Form(BaseModel):
    name: str
    nickname: str | None
    branch: str = "Main"
    email: str | None = None

Form()
```
```text
2 validation errors for Form
name
  Field required [type=missing, input_value={}, input_type=dict]
nickname
  Field required [type=missing, input_value={}, input_type=dict]
```

Notice `nickname`. Allowing `None` did **not** make it skippable. Only a default does that.

```python
print(Form(name="Ana", nickname=None))
```
```text
name='Ana' nickname=None branch='Main' email=None
```

**In this project.** `Concept.ring` is `Ring | None = None`, the last row of the table. The extract stage creates a concept before anyone knows its ring, so the field has to be skippable, and "not known yet" has to be a legal answer.

## 7. Extra rules with `Field`

**In plain English.** "A whole number" still allows an age of minus 5. `Field(...)` is the small print beside the box: "between 0 and 120".

**The technical term.** These limits are **constraints**.

**Example.**

```python
from pydantic import Field

class Member(BaseModel):
    name: str = Field(min_length=1)
    age: int = Field(ge=0, le=120)
    favourite_genres: list[str] = Field(default_factory=list)

Member(name="", age=500)
```
```text
2 validation errors for Member
name
  String should have at least 1 character [type=string_too_short, input_value='', input_type=str]
age
  Input should be less than or equal to 120 [type=less_than_equal, input_value=500, input_type=int]
```

| You write | It means |
|---|---|
| `ge=0` | **g**reater than or **e**qual to 0 |
| `le=120` | **l**ess than or **e**qual to 120 |
| `gt=0`, `lt=120` | Strictly greater than, strictly less than |
| `min_length=1` | At least 1 character, or at least 1 item in a list |
| `pattern=r"^https?://"` | Text must match this pattern |
| `default=0.0` | If skipped, use 0.0 |
| `default_factory=list` | If skipped, make a new empty list |

**The `=` sign trap.** In `age: int = Field(ge=0, le=120)`, the `=` looks like it sets a default. It doesn't. `Field(...)` is carrying rules, and none of them is a default, so `age` is still required. For a default you must say so: `Field(default=18, ge=0)`.

**In this project.** `trust_tier` must be 1 to 7, `importance` must be 0 to 1, and a `Claim` cannot have an empty `excerpt`. The rule "no claim without a source" is enforced by lines like these.

## 8. Unknown boxes: ignore or refuse?

**In plain English.** Someone writes an extra box on the form in pen. By default Pydantic's clerk shrugs and throws it away without telling you. That is dangerous when the extra box is really a typo.

**The technical term.** This is the `extra` setting. The default is `"ignore"`; we use `"forbid"`. Settings for a whole model go in **`model_config`**.

**Example.** First the default. `emial` is a typo for `email`:

```python
class RelaxedForm(BaseModel):
    name: str
    email: str | None = None

print(RelaxedForm(name="Ana", emial="ana@example.org"))
```
```text
name='Ana' email=None
```

The address vanished silently. Now with `forbid`:

```python
from pydantic import ConfigDict

class CarefulForm(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    email: str | None = None

CarefulForm(name="Ana", emial="ana@example.org")
```
```text
1 validation error for CarefulForm
emial
  Extra inputs are not permitted [type=extra_forbidden, input_value='ana@example.org', input_type=str]
```

**In this project.** `StrictModel` contains only this setting, and every other model inherits from it. One line protects them all:

```mermaid
flowchart TD
    base["<b>BaseModel</b><br/>from Pydantic: gives checking"]:::work
    strict["<b>StrictModel</b><br/>ours: refuses unknown fields"]:::work
    base --> strict
    strict --> s1["Source"]:::good
    strict --> s2["Claim"]:::good
    strict --> s3["Concept"]:::good
    strict --> s4["Link"]:::good
    strict --> s5["and the rest"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

## 9. Forms inside forms

**In plain English.** A loan slip might contain a whole membership card and a list of books. The clerk checks the slip, then opens each smaller form and checks that too.

**The technical term.** These are **nested models**. You use one model as the type of a field in another.

**Example.**

```python
class Book(BaseModel):
    title: str
    pages: int

class Loan(BaseModel):
    borrower: Member
    books: list[Book]

Loan.model_validate({
    "borrower": {"name": "Ana", "age": 34},
    "books": [
        {"title": "Cooking for One", "pages": 120},
        {"title": "Bicycle Repair", "pages": "lots"},
    ],
})
```
```text
1 validation error for Loan
books.1.pages
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='lots', input_type=str]
```

`books.1.pages` is an address. Follow the thick arrows like directions:

```mermaid
flowchart TD
    loan["<b>Loan</b>"]:::input
    loan -->|borrower| ana["Ana ✓"]:::good
    loan ==>|books| books["List of books"]:::input
    books -->|0| b0["Cooking for One ✓"]:::good
    books ==>|1| b1["Bicycle Repair"]:::input
    b1 -->|title| t["Bicycle Repair ✓"]:::good
    b1 ==>|pages| p["'lots' ✗"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Python counts from 0, so `1` means the *second* book. `Loan.model_validate(some_dict)` does the same checking as `Loan(...)`, and is handy when your data is already in a dictionary.

**In this project.** A `Link` contains a `Claim`. A `Concept` contains a list of `Definition`s.

## 10. Rules you write yourself

**In plain English.** Some rules involve two boxes: "if this is a child membership, there must be a guardian." The small print on one box can't see the other box. So the clerk does a final read of the whole form.

**The technical term.** A **model validator** is a function of yours that Pydantic runs for you. `mode="after"` means "after the individual fields have passed".

**Example.**

```python
from pydantic import model_validator

class Membership(BaseModel):
    age: int = Field(ge=0, le=120)
    is_child: bool = False
    guardian: str | None = None

    @model_validator(mode="after")
    def child_needs_guardian(self):
        if self.is_child and self.guardian is None:
            raise ValueError("a child member needs a guardian")
        return self

Membership(age=8, is_child=True)
```
```text
1 validation error for Membership
  Value error, a child member needs a guardian [type=value_error, input_value={'age': 8, 'is_child': True}, input_type=dict]
```

- `@model_validator(mode="after")` tells Pydantic to run this function as its last check. You never call it yourself.
- `self` is the form with its boxes already checked.
- `raise ValueError("...")` means "reject it, and here is why". Pydantic turns it into a `ValidationError`.
- `return self` means "approved, pass it on". Don't forget this line.

No field name appears above the message, because the problem belongs to the whole form.

```mermaid
flowchart TD
    d["Data arrives"]:::input --> f{"Does every field<br/>pass its own check?"}:::work
    f -->|yes| v{"Does your validator<br/>approve the whole form?"}:::work
    f -->|"no: your validator<br/>never runs"| e["ValidationError"]:::bad
    v -->|"yes: return self"| o["Object"]:::good
    v -->|"no: raise ValueError"| e
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

So if a field fails, an "after" validator does not run. With `Membership(age=500, is_child=True)` you see only the age error. Fix that, and the guardian error can then appear.

There is also `@field_validator("name")`, for a custom rule about a single field. We don't use it in the schema yet.

**In this project.** `Concept` uses a model validator to say "a contested concept needs at least 2 definitions". `Link` uses one to say "a link cannot point from a concept to itself".

## 11. Getting data in and out

**In plain English.** Python objects live only while your program runs. To save one or send it somewhere, you turn it into text, usually **JSON**. Later you turn the text back into an object, and it gets checked again on the way in.

**The technical term.** Object to text is **serialization**. Text to object is parsing and validation.

```mermaid
flowchart TD
    in1["JSON text"]:::input -->|model_validate_json| check{"Checked"}:::work
    in2["Dictionary"]:::input -->|model_validate| check
    check -->|good| obj["<b>Member object</b>"]:::good
    check -->|bad| err["ValidationError"]:::bad
    obj -->|model_dump_json| out1["JSON text"]:::input
    obj -->|model_dump| out2["Dictionary"]:::input
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**Example.** A round trip:

```python
ana = Member(name="Ana", age=34)

text = ana.model_dump_json()
print(text)

same_ana = Member.model_validate_json(text)
print(same_ana == ana)
```
```text
{"name":"Ana","age":34,"favourite_genres":[]}
True
```

To remember the names: **validate** goes in, **dump** goes out, and **`_json`** means the other side is JSON text rather than a dictionary. "In" methods are called on the class (`Member.`), because no object exists yet. "Out" methods are called on the object (`ana.`).

**In this project.** Stages save their results under `runs/<run_id>/` as files, and later stages load them. Checking on the way in is what "typed boundaries" means. `tests/test_schema.py` includes this same round trip.

## 12. What Pydantic does *not* do

**It does not check that data is true.** `Member(name="Ana", age=34)` passes even if Ana is 50. In our project, a `Claim` with an invented excerpt has a perfectly good *shape*. Checking that the excerpt really appears on the page is the verify stage's job (section 05).

**It does not keep watching.** By default it checks when the object is created, not when you change it later:

```python
ana = Member(name="Ana", age=34)
ana.age = "banana"
print(ana.age)
```
```text
banana
```

If you need that checked, set `ConfigDict(validate_assignment=True)`. Our models don't set it, so creating a new object is safer than editing an old one.

**It does not check your defaults.** Write `age: int = "banana"` and skip the field, and you get a banana. Pydantic trusts what the form's designer wrote.

**It does not fix bad data.** It converts the clear cases and refuses the rest. Deciding what to do next is your code's job.

## 13. Putting it together: one real example from MindMapper

Suppose the extractor produces this link about bicycles. It has three mistakes. Try to spot them first.

```python
from MindMap.schema import Link

Link.model_validate({
    "from_concept": "brake",
    "to_concept": "bicycle",
    "link_type": "part",
    "claim": {
        "statement": "A brake is part of a bicycle.",
        "source_url": "example.org",
        "excerpt": "",
    },
})
```
```text
3 validation errors for Link
link_type
  Input should be 'is_a_kind_of', 'is_part_of', 'is_used_for' or 'is_related_to' [type=enum, input_value='part', input_type=str]
claim.source_url
  String should match pattern '^https?://' [type=string_pattern_mismatch, input_value='example.org', input_type=str]
claim.excerpt
  String should have at least 1 character [type=string_too_short, input_value='', input_type=str]
```

| Error | What caught it | Section |
|---|---|---|
| `link_type` | The field's type is an **enum**: a fixed menu of allowed answers, like a drop-down list | Lecture 01, 5.9 |
| `claim.source_url` | A `pattern` constraint inside a nested model | 7 and 9 |
| `claim.excerpt` | A `min_length` constraint inside a nested model | 7 and 9 |

The "no self-links" validator did not run, because some fields had already failed (section 10).

To run this one yourself, start Python from the project folder with:

```bash
PYTHONPATH=src .venv/bin/python
```

### Cheat sheet

| I want to... | Write |
|---|---|
| Make a form | `class Member(BaseModel):` |
| Add a required box | `name: str` |
| Add a box with a default | `branch: str = "Main"` |
| Add a box that can be skipped or empty | `email: str \| None = None` |
| Limit a number | `age: int = Field(ge=0, le=120)` |
| Forbid empty text | `name: str = Field(min_length=1)` |
| Default to an empty list | `tags: list[str] = Field(default_factory=list)` |
| Refuse unknown boxes | `model_config = ConfigDict(extra="forbid")` |
| Put a form in a form | `borrower: Member` |
| Compare two boxes | `@model_validator(mode="after")` |
| Check a dictionary | `Member.model_validate(data)` |
| Check JSON text | `Member.model_validate_json(text)` |
| Get a dictionary | `ana.model_dump()` |
| Get JSON text | `ana.model_dump_json()` |

## 14. Check your understanding (optional)

Answers are below.

1. On which line does the checking happen: `age: int`, or `Member(name="Ana", age=34)`?
2. What does `Member(name="Ana", age="34").age` give you: text or a number?
3. Is `notes: str | None` skippable?
4. Is `pages: int = Field(ge=1)` required?
5. An error is at `definitions.0.trust_tier`. Where do you look?
6. A `Claim` passes validation. Do you now know it is true?

**Answers**

1. `Member(...)`. The other line only describes the form.
2. The number `34`. It was converted.
3. No. It may be `None`, but you must say so. Add `= None` to make it skippable.
4. Yes. `Field` holds a rule here, not a default.
5. The `trust_tier` of the first definition.
6. No. You know only that it has the right shape.

## 15. Where to go next

- Your own schema, block by block: [walkthrough 03](walkthroughs/03-schema/0-overview.md)
- The design reasons behind it: [lecture 01](lectures/01-ontology-schema/0-overview.md)

Official docs (checked 2026-12-21):
[models](https://pydantic.dev/docs/validation/latest/concepts/models/) ·
[fields](https://pydantic.dev/docs/validation/latest/concepts/fields/) ·
[validators](https://pydantic.dev/docs/validation/latest/concepts/validators/) ·
[what converts to what](https://pydantic.dev/docs/validation/latest/concepts/conversion_table/) ·
[strict mode](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/) ·
[serialization](https://pydantic.dev/docs/validation/latest/concepts/serialization/) ·
[settings](https://pydantic.dev/docs/validation/latest/concepts/config/)
