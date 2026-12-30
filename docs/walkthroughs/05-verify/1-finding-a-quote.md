# Part 1: Finding a quote

*Walkthrough 05 · [Overview](../05-verify.md) · Next: [Part 2, Checking a page](2-checking-a-page.md)*

This part covers the first half of `verify.py`: everything up to and including `find_on_page`.

## The beginning of the file

```python
"""Pipeline: verify (section 05). Keeps only what the saved page really says. No model.

Spec: docs/lectures/05-verify-and-merge/5-putting-it-together.md. Tests: tests/test_verify.py.
"""
import re
from pathlib import Path
from typing import Literal

from MindMap.schema import Source, StrictModel
from MindMap.tools.extract import Extraction, PageFindings
from MindMap.trace import write_trace_event
```

`re` is Python's tool for finding pieces of text that follow a pattern. `Literal` lets us list the only values that a box may have.

Look at what is *not* imported: nothing from `llm.py`. This file can't ask a model anything. That's the rule "string check, not an LLM" from `PLAN.md`, and you can see it in the first few lines.

```python
# A shorter quote, such as "the dough", is on almost every page and proves nothing.
MIN_EXCERPT_WORDS = 3
```

A number that somebody chose deserves a name and a reason. If it stood as a bare `3` in the middle of the code, you wouldn't know what it was for, or that you're free to change it.

## The pattern that cuts the text

```python
# Cuts a text into pieces. The order matters: the first line that fits wins.
PIECE = re.compile(
    r"""
    (?P<footnote> \[ (?: \d+ | [a-z] ) \] )   # a footnote mark: [1] or [a]
    | \d+ (?: [.,] \d+ )+                     # a number such as 3.5 stays in one piece
    | \w+ (?: ['’‑–-] \w+ )*                  # so does a word such as can't or well-known
    | [^\w\s]                                 # any other sign, by itself
    """,
    re.VERBOSE,
)
```

This is a **regular expression**: a pattern that describes what a piece of text looks like. It's dense, so let's take it slowly.

`re.VERBOSE` lets us spread the pattern over several lines, with comments. Spaces in it mean nothing. They're only there for us.

Each line describes one kind of piece, and `|` means "or". At each position in the text, Python tries the lines from top to bottom, and takes the first that fits. If none fits, as with a space, it moves on.

These are the building blocks:

| Sign | Means |
|---|---|
| `\d` | One digit |
| `\w` | One letter, digit or underscore |
| `\s` | A space or a line break |
| `+` | One or more of the thing before it |
| `*` | None, one or more of the thing before it |
| `[.,]` | One of these signs |
| `[^...]` | One sign that is *not* one of these |
| `\[` | A real square bracket (without `\`, it has a special meaning) |
| `(?: ... )` | Keeps things together, like brackets in arithmetic |
| `(?P<footnote> ... )` | The same, and gives the piece a name |

Now the four lines.

**Line 1, footnote marks:** a square bracket, then digits or one small letter, then a closing bracket. That fits `[1]` and `[a]`. It doesn't fit `[citation needed]`, and that's on purpose. That one is a warning, and we don't want to lose it.

**Line 2, numbers with a point or comma inside:** digits, then a point or comma, then more digits. So `3.5` and `1,000` each stay in one piece. Without this line, `3.5` would become `3`, `.` and `5`, and the quote "grew by 3" would be found inside "grew by 3.5".

**Line 3, words:** letters, and then perhaps an apostrophe or a short dash with more letters. So `can't` and `well-known` stay in one piece. A plain word such as `flour` fits too, because `*` allows "none".

**Line 4, everything else:** a single sign that's neither a letter nor a space, such as a comma.

**Why the order matters.** If line 3 came before line 2, it would take the `3` of `3.5` as a word, and line 2 would never get its chance.

**The alternative I rejected** is `text.split()`, which cuts at spaces. It's much simpler. But then "ferment." with its full stop is a different piece from "ferment", and a quote that stops just before the full stop would be thrown out.

## Signs that look different but mean the same

```python
# Curly and straight quote marks, and long and short dashes, count as the same sign.
SAME_SIGNS = str.maketrans("‘’“”‑–—", "''\"\"---")
```

`str.maketrans` makes a translation table for signs. The first text has the fancy signs, the second has the plain ones, and they're matched by position: the first with the first, the second with the second, and so on. Both texts have seven signs. If the lengths differed, Python would stop with an error as soon as the file is loaded.

In the second text, `\"` is just a `"`. The backslash is needed because the text itself is written between quote marks.

## Two shapes for the result

```python
class Rejected(StrictModel):
    """Something the model wrote that the page does not support, and what was wrong."""

    kind: Literal["concept", "person", "link", "other_name", "said_by"]
    name: str
    text: str  # what we looked for on the page
    problem: str
```

One `Rejected` is one thing that we removed. `kind` can only be one of the five words in the list. `name` tells you which card it was. `text` is what we looked for and didn't find.

```python
class VerifiedPage(StrictModel):
    """The findings of one page that passed the check, and a record of what did not."""

    source: Source
    clean_file: str
    findings: PageFindings
    rejected: list[Rejected]
```

This is what `verify` gives back. It looks a lot like the `Extraction` from section 04. Two things differ: the cost is gone, because checking is free, and there's a list of what was rejected. It has its own name, so that you can tell checked findings from unchecked ones.

## Cutting a text

```python
def split_into_pieces(text: str) -> list[tuple[str, int, int]]:
    """Cut a text into (piece, start, end). Leaves out spaces and footnote marks."""
    return [
        (match.group().translate(SAME_SIGNS).casefold(), match.start(), match.end())
        for match in PIECE.finditer(text)
        if not match["footnote"]
    ]
```

`PIECE.finditer(text)` walks through the text and gives one `match` for each piece. For each, we keep three things: the piece itself, and the positions where it starts and ends.

The piece is tidied in two steps. `.translate(SAME_SIGNS)` swaps the fancy signs for plain ones. `.casefold()` removes capitals. It's like `.lower()`, but it also handles letters from other languages, such as the German ß.

`match["footnote"]` asks: was it line 1 of the pattern that fitted? If so, there's something in it, and `if not` skips the piece.

**Why keep the positions?** Because tidying loses information. From "a mix of flour and water that", nobody can tell where the `[1]` was. With the positions, we can go back to the untouched page.

```python
from MindMap.pipeline.verify import split_into_pieces

text = "Water[1], can't"
for piece, start, end in split_into_pieces(text):
    print(piece, start, end, "->", text[start:end])
```
```text
water 0 5 -> Water
, 8 9 -> ,
can't 10 15 -> can't
```

Positions 5 to 8 are missing. That's where `[1]` is.

## Finding the quote

```python
def find_on_page(wanted: str, page_text: str) -> str | None:
    """Return the page's own words for `wanted`, or None if they are not there.

    Forgives capitals, spacing, footnote marks and the style of quote marks and dashes.
    Every word and every other sign must match, in the same order.
    """
    wanted_pieces = [piece for piece, _, _ in split_into_pieces(wanted)]
    page = split_into_pieces(page_text)
    page_pieces = [piece for piece, _, _ in page]
    length = len(wanted_pieces)
    if length == 0:
        return None

    for first in range(len(page_pieces) - length + 1):
        if page_pieces[first : first + length] == wanted_pieces:
            start = page[first][1]
            end = page[first + length - 1][2]
            return page_text[start:end]
    return None
```

First, both texts are cut into pieces. `for piece, _, _ in ...` takes the three things apart. The underscore is a habit among programmers. It means "I don't need this one".

If the quote has no pieces at all, we say "not found". Without this check, an empty quote would be "found" at every position, since nothing is missing.

Then we slide along the page. Imagine the quote on a strip of paper that you move along the text, one piece at a time. At each position you ask: do all pieces match? `page_pieces[first : first + length]` is the part of the page under your strip.

The strip has to stop in time, or it would stick out over the end. That's what `len(page_pieces) - length + 1` is for. The `+ 1` is easy to forget, because `range` stops one *before* its last number. Without it, a quote at the very end of a page would never be found. That's one of the mistakes my tests didn't notice at first.

When everything matches, we look up where the first piece starts and where the last one ends, and cut that part out of the untouched page. So what comes back is always literally on the page.

**A trap to know about:** if the sentence is on the page twice, you get the first place. For our purpose, that's fine.

## Other names may be in the plural

```python
def other_name_is_on_page(name: str, page_text: str) -> bool:
    """Say whether the page uses `name` or its regular plural, such as "ANNs" for "ANN"."""
    forms = [name, name + "s", name + "es"]
    if name.endswith("y"):
        forms.append(name[:-1] + "ies")
    return any(find_on_page(form, page_text) is not None for form in forms)
```

This was added after the first real page. The model had read "Artificial Neural Networks (ANNs)", and gave "ANN" and "neural network" as other names. That's sensible, because we ask for names in the singular. But the page only has the plurals, so both were thrown out.

`forms` is a list with the name itself, and the name with the usual English endings: starter**s**, dish**es**, pastr**ies**. `any(...)` is true as soon as one of them is on the page.

- **Only for other names.** A quote must still be exact. And if the page says "Bakers", that doesn't mean there's a person called Baker.
- **What it misses:** irregular plurals, such as "leaves" for "leaf". Then the name is lost, but the concept stays.
- **The alternative I rejected** is to look for the letters only. Then "bake" would be found inside "Bakers".

## Try it yourself

Before you run this, try to say which of the four will be found:

```python
from MindMap.pipeline.verify import find_on_page

page_text = "The starter rose 3.5 cm.[2] It wasn’t warm in the well-known bakery."
for quote in ["rose 3.5 cm. It wasn't warm", "rose 3", "in the well", "the bakery"]:
    print(repr(find_on_page(quote, page_text)))
```
```text
'rose 3.5 cm.[2] It wasn’t warm'
None
None
None
```

The first is found, over the footnote mark and with a different apostrophe. "in the well" isn't, because "well-known" is one piece. "the bakery" isn't either, because "well-known" stands in between.

**Something to change:** in a scratch copy, delete line 2 of the pattern and run this again. What happens to "rose 3"?

## Where this leaves us

We can now ask of any text whether it's on a page, and get the page's own words back. `find_on_page` doesn't know what a card is. In part 2, `verify` uses it for each box that needs proof.

**Next:** [Part 2, Checking a page](2-checking-a-page.md)
