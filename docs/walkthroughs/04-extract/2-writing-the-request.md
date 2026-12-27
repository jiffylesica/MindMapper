# Part 2: Writing the request

*Walkthrough 04 · [Overview](../04-extract.md) · Previous: [Part 1](1-the-instructions.md) · Next: [Part 3, Asking and checking](3-asking-and-checking.md)*

We have instructions, a page and a form. `build_request` puts them together into one question. It doesn't send anything. That's its main strength: you can call it, print the result, and see exactly what a model would see.

## The top of the file

```python
"""Tool: extract (section 04). Asks the model which concepts, people and links are on a page.

Spec: docs/lectures/04-extraction/4-putting-it-together.md. Tests: tests/test_extract.py.
"""
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pydantic import Field, ValidationError

from MindMap.llm import call_llm
from MindMap.schema import LinkType, Source, StrictModel
from MindMap.tools.read import CleanPage
from MindMap.trace import write_trace_event
```

Most of these are old friends. Three are worth a word:

- `ValidationError` is the error Pydantic raises when an answer doesn't fit the form. We need its name to be able to catch it, in part 3.
- `call_llm` and `write_trace_event` are your own functions from section 02.
- What's *missing* is `anthropic`. Only `llm.py` may import that library, and there's a test that checks it.

## The function

```python
def build_request(page: CleanPage, *, topic: str, model: str, max_tokens: int) -> dict[str, Any]:
    """Build the request for one page: instructions, the page as JSON data, and the form."""
    # The page comes before the topic: long text first, the question last.
    # ensure_ascii=False keeps letters such as "é", so that excerpts can be copied exactly.
    content = json.dumps(
        {"page_title": page.source.title, "page_text": page.text, "topic": topic},
        ensure_ascii=False,
    )
    form = {"type": "json_schema", "schema": PageFindings.model_json_schema()}
    return {
        "model": model,
        "max_tokens": max_tokens,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": content}],
        "output_config": {"format": form},
    }
```

It takes a page and gives back a dictionary. Let's go through it in three steps.

**First, the box with the page.** `json.dumps` turns the three pieces into one text with labels. That's the labelled box from part 3 of the lecture: the page can't break out of it, because any quotation mark inside the page gets a `\` in front.

The *order* in the box is on purpose. The page comes first, and the topic last. Anthropic found that models do better with long texts if the long part comes first and the question at the end. It's a bit like handing someone a report and then saying what you want to know, when they've just finished reading.

`ensure_ascii=False` keeps an é an é. The model has to copy sentences exactly, so it should see them exactly.

**Then, the form.** `PageFindings.model_json_schema()` describes the empty form, as we saw in part 1 of the lecture. It's put in a small dictionary that says what kind of description it is.

**Finally, the request.** This is the dictionary that `call_llm` expects. Look at where things go: our instructions are in `system`, and the page is in `messages`. They never touch.

## Look at one yourself

Start Python with `.venv/bin/python` and paste this. It makes a small page by hand and prints what would be sent:

```python
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import build_request
from MindMap.tools.read import CleanPage

page = CleanPage(
    source=Source(
        title="How sourdough works",
        url="https://baking.example/sourdough",
        trust_tier=5,
        source_type=SourceType.ARTICLE,
    ),
    text='The wild yeast in the starter makes the dough rise. A café calls it "magic".',
    clean_file="clean/sourdough.txt",
)
request = build_request(page, topic="how sourdough works", model="pretend-model", max_tokens=2000)

print(list(request))
print(request["messages"][0]["content"])
print(request["system"][:89])
```
```text
['model', 'max_tokens', 'system', 'messages', 'output_config']
{"page_title": "How sourdough works", "page_text": "The wild yeast in the starter makes the dough rise. A café calls it \"magic\".", "topic": "how sourdough works"}
You help build a concept map: a picture of the main ideas in a field, made for newcomers.
```

Look at the second line of the output. The é is still an é, and the quotation marks around "magic" have a `\` in front. That's the box doing its work.

Now look for the address of the page. It isn't there. Neither is the trust tier. The model doesn't get them, because it doesn't need them, and we'll add them ourselves.

## Why it's done this way

**Why is this a function of its own?** The rejected alternative is to do it all inside `extract`. Then the only way to see a request would be to send it.

**Why is there nothing in it that changes by itself,** such as the date? Because `call_llm` recognises a question by its exact text. If the time were in there, every question would be new, nothing would ever be replayed, and you'd pay for the same page each time.

**A thing to remember when you change the instructions:** the request changes with them. So every page counts as a new question, and running it again costs money. That's correct, because you *want* new answers. But try a change on two or three pages before you run forty.

## Where this leaves us

We can now turn any page into a complete question, look at it, and be sure that the same page always gives the same question. Nothing has been asked yet.

**Next:** [Part 3, Asking and checking](3-asking-and-checking.md)
