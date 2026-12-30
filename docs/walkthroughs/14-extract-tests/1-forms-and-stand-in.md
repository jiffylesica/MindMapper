# Part 1: The forms and the stand-in

*Walkthrough 14 · [Overview](0-overview.md) · Next: [Part 2, Asking](2-asking.md)*

This part has no tests in it. It shows the things that all the tests use: first the forms in `extract.py`, and then the page, the prepared answer and the stand-in in `test_extract.py`.

## The forms, in `extract.py`

You met `FoundConcept` in the lecture. Here are all three cards as they are in the file:

```python
# The next four models are the form the model fills in. Every box is required, the quote
# comes first, and no item ends with a long text (lecture 04, part 1).
class FoundConcept(StrictModel):
    excerpt: str = Field(min_length=1, description="Copied word for word from the page.")
    definition: str = Field(min_length=1, description="What it is, using only the excerpt.")
    name: str = Field(min_length=1, description="The usual name, in the singular.")
    other_names: list[str] = Field(description="Other names the page uses. Empty if none.")
    said_by: str | None = Field(description="Who the page says defined it, or null.")


class FoundPerson(StrictModel):
    excerpt: str = Field(min_length=1, description="Copied word for word from the page.")
    why_they_matter: str = Field(min_length=1, description="Using only the excerpt.")
    name: str = Field(min_length=1)


class FoundLink(StrictModel):
    excerpt: str = Field(min_length=1, description="Copied word for word from the page.")
    statement: str = Field(min_length=1, description="The connection in one sentence.")
    from_concept: str = Field(min_length=1)
    to_concept: str = Field(min_length=1)
    link_type: LinkType
```

Two things to look at.

**The order of the boxes.** The quote is first, so that the model has the evidence in front of it before it writes about it. The last box is always a short one, because a list can otherwise stop too early. Both reasons are in part 1 of the lecture.

**`min_length=1`.** It means "at least one letter". The API accepts this rule but doesn't apply it, so an empty quote *could* come back. Our own check refuses it. One of the tests in part 5 makes sure of that.

Then there are two containers:

```python
# These findings are not checked yet: section 05 does that. (This is a comment on purpose:
# a docstring would be sent to the model as part of the form.)
class PageFindings(StrictModel):
    concepts: list[FoundConcept]
    people: list[FoundPerson]
    links: list[FoundLink]


class Extraction(StrictModel):
    """The findings of one page, stamped with the source by our code, not by the model."""

    source: Source
    clean_file: str
    findings: PageFindings
    cost_usd: float
```

`PageFindings` is the form that we send: three lists. `Extraction` is never sent. It's what our own code makes afterwards, with the source and the cost added. If you ever wonder "did the model write this, or did we?", look at which of the two it's in.

The comment above `PageFindings` warns about something you might not expect. If you give a class a description in `"""`, Pydantic copies it into the form, and the model reads it. So a note to yourself belongs in a `#` comment.

Below that are the two functions, `build_request` and `extract`. They're explained in [the code walkthrough](../13-extract/0-overview.md).

## The top of `test_extract.py`

```python
"""Acceptance tests for section 04: extract. No network and no money: the model is pretend."""
import json

import pytest

from MindMap.schema import Source, SourceType
from MindMap.tools.extract import (
    SYSTEM_PROMPT,
    Extraction,
    FoundConcept,
    FoundLink,
    FoundPerson,
    PageFindings,
    build_request,
    extract,
)
from MindMap.tools.read import CleanPage
```

`json` packs and unpacks text, and `pytest` runs the tests. Everything else is ours: the forms and functions being tested, and the pieces we need to make a page by hand.

## The practice page, in `test_extract.py`

Every test uses the same page: the sourdough page from the lecture.

```python
TEXT = (
    "Sourdough bread is made without packaged yeast. Instead, bakers use a sourdough starter, "
    "a mix of flour and water that has been left to ferment. "
    "The wild yeast in the starter makes the dough rise.\n"
    'Food writer Ana Brook calls the starter "the heart of the bakery". '
    "A café in Riverton has kept the same starter alive since 1950."
)
PAGE = CleanPage(
    source=Source(
        title="How sourdough works",
        url="https://baking.example/sourdough",
        trust_tier=5,
        source_type=SourceType.ARTICLE,
    ),
    text=TEXT,
    clean_file="clean/sourdough.txt",
)
```

`CleanPage` is what `read` normally gives us. Here we fill it in by hand. That way these tests don't depend on `fetch` or `read`. If one of those breaks, these tests stay green, and you know where to look.

The text isn't as innocent as it looks. It has a line break (`\n`), quotation marks around "the heart of the bakery", and an é. Those are the three things that most easily get damaged when text is packed up and unpacked. If our code handles this page, it handles ordinary ones.

## The prepared answer

```python
CONCEPT = {
    "excerpt": "a sourdough starter, a mix of flour and water that has been left to ferment",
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
FINDINGS = {"concepts": [CONCEPT], "people": [PERSON], "links": [LINK]}
```

This is a good answer: one concept, one person and one link, each with a real quote from the page. They're plain dictionaries, because the model's answer arrives as JSON and not as Python objects.

`"said_by": None` is worth a look. The page doesn't say who defined a starter. So the honest answer is "nobody", and the box is still there.

## The stand-in

```python
class FakeSend:
    """Stands in for the model: always gives the same answer, and keeps every request."""

    def __init__(self, answer=FINDINGS, stop_reason="end_turn"):
        self.answer = answer if isinstance(answer, str) else json.dumps(answer)
        self.stop_reason = stop_reason
        self.requests = []

    def __call__(self, request):
        self.requests.append(request)
        return {
            "content": [{"type": "text", "text": self.answer}],
            "stop_reason": self.stop_reason,
            "usage": {"input_tokens": 1000, "output_tokens": 500},
        }
```

If you remember `FakeSend` from section 02, this one does two more things.

**You can choose its answer.** `answer=FINDINGS` is the good answer from above. A test can pass in something else. If it's a piece of text, it's used as it is. If it's a dictionary, `json.dumps` turns it into JSON text, because that's what a real model would send.

**It keeps every request.** `self.requests` is a list of everything it was asked. So afterwards a test can check *what* was asked, and how often.

`__call__` is the method that Python runs when you use the object like a function. That's what lets us write `send(request)`, whether `send` is this stand-in or the real thing.

The numbers in `usage` never change: 1000 tokens in, 500 out. That makes it easy to know what the cost should be.

## Three shortcuts

```python
def ask(run_dir, send, **changes):
    settings = {
        "topic": "how sourdough works",
        "model": "pretend-model",
        "max_tokens": 2000,
        "reason": "learn about bread",
        "input_usd_per_mtok": 2.0,
        "output_usd_per_mtok": 10.0,
        "max_usd": 1.0,
    } | changes
    return extract(PAGE, run_dir, send=send, **settings)


def make_request():
    return build_request(PAGE, topic="how sourdough works", model="pretend-model", max_tokens=2000)


def events(run_dir):
    return [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines()]
```

`ask` runs `extract` with ordinary settings, so that each test only has to mention what's special about it. If a test needs a budget of zero, it writes `ask(..., max_usd=0.0)`. The `| changes` then replaces that one setting.

`make_request` only builds a request and sends nothing. The tests in part 2 use it.

`events` reads the diary and gives you a list with one dictionary per line.

## Where this leaves us

There's one page, one good answer, and a stand-in that gives whatever answer we choose and remembers what it was asked. Every test in the next parts follows the same pattern: use one of the shortcuts, then look at what happened.

**Next:** [Part 2, Asking](2-asking.md)
