# Walkthrough 11: searching (`search.py`)

*Before this: [Walkthrough 10, reading a page](../10-read/0-overview.md) · After this: [Walkthrough 12, the section 03 tests](../12-web-tests/0-overview.md) · [Reading guide](../../README.md)*

Covers `src/MindMap/tools/search.py`. Read [walkthrough 08](../08-web/0-overview.md) first. The ideas are in lecture 03, sections 5.7 and 6, and the tests are group 6 in [walkthrough 12](../12-web-tests/0-overview.md). For how it fits with the other files, see `docs/web-tools-map.md`.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is an error.

## 1. Purpose and big picture

### The whole idea in one minute

You don't knock on every door on the street to ask for a bread recipe. You ask one well-informed neighbour: "Who has something about bread?" They give you a short list: a name, an address and a hint for each.

**`search` asks that neighbour and writes down a tidy list.** The neighbour is Wikipedia's search. The list isn't the recipes. For those, you still need `fetch`.

```mermaid
flowchart TD
    s1{"<b>1.</b> Is this search<br/>already saved?"}:::work
    s1 -->|no| s2["<b>2.</b> Ask politely"]:::work
    s2 --> s3{"<b>3.</b> Is it a<br/>real answer?"}:::work
    s3 -->|no| fail["Diary line,<br/>RuntimeError"]:::bad
    s3 -->|yes| s4["<b>4.</b> Save the reply"]:::work
    s1 -->|yes| s5["<b>5.</b> Make a tidy list,<br/>diary line"]:::work
    s4 --> s5
    s5 --> ok["A list of<br/>SearchResult"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| In the story | In the code |
|---|---|
| The well-informed neighbour | `WIKIPEDIA_API` |
| Your question | `query` |
| "Give me at most ten" | `max_results` |
| Their scribbled note | The reply, as JSON |
| One line on your tidy list | A `SearchResult` |
| Your notes from this morning | `search/<fingerprint>.json` |

## 2. Block by block

### First, two pieces of Python this file uses

**1. A list built in one line.** `[do_something(x) for x in things]` does something with each item, and collects the results:

```python
names = ["bread", "soup"]
print([name.upper() for name in names])
print([name.upper() for name in []])
```
```text
['BREAD', 'SOUP']
[]
```

Look at the second one. With nothing to work on, you simply get an empty list, and no error.

**2. `x if condition else y` picks one of two values.**

```python
saved = True
print("from my notes" if saved else "asked the neighbour")
```
```text
from my notes
```

### Group 1: the top of the file

*Question: what do we need, and what does one result look like?*

```python
"""Tool: search (section 03). Asks Wikipedia which pages match some words.

Spec: docs/lectures/03-getting-pages/0-overview.md, section 7. Tests: tests/test_web.py, group 6.
"""
import hashlib
import html
import json
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx
from pydantic import BaseModel

from MindMap.tools.web import polite_get
from MindMap.trace import write_trace_event
```

Most of these you know from `fetch.py`. Three are new:

| Import | What we use it for |
|---|---|
| `re` | Finding and removing tags in the hint |
| `html` | Turning `&amp;` back into `&` |
| `quote` | Writing a title safely in an address |

```python
WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
WIKIPEDIA_PAGE = "https://en.wikipedia.org/wiki/"
```

The first is where we ask. The second is the start of every article's address. Capital letters tell the reader: "this never changes while the program runs".

```python
class SearchResult(BaseModel):
    """One page that might be worth fetching."""

    title: str
    url: str
    snippet: str
```

One line on your list: name, address, hint. The comment says "*might* be worth fetching", because a search result is only a suggestion.

### Group 2: tidying up one result

*Question: how does a scribble become a clean line?*

```python
def make_result(item: dict[str, Any]) -> SearchResult:
    """Turn one item from Wikipedia's reply into a SearchResult."""
    without_tags = re.sub(r"<[^>]+>", "", item["snippet"])
    return SearchResult(
        title=item["title"],
        url=WIKIPEDIA_PAGE + quote(item["title"].replace(" ", "_")),
        snippet=html.unescape(without_tags),
    )
```

Let's try it on one item:

```python
from MindMap.tools.search import make_result

item = {
    "title": "Who's hungry?",
    "snippet": 'A <span class="searchmatch">bread</span> &amp; butter story',
    "wordcount": 1200,
}
result = make_result(item)
print(result.title)
print(result.url)
print(result.snippet)
```
```text
Who's hungry?
https://en.wikipedia.org/wiki/Who%27s_hungry%3F
A bread & butter story
```

**Slowly.**

1. `re.sub(r"<[^>]+>", "", ...)` removes the tags. The pattern means: a `<`, then anything that isn't a `>`, then a `>`.
2. The title is copied as it is.
3. For the address, spaces become `_`, and `quote` turns special characters into codes. The `?` becomes `%3F`. Without that, everything after the `?` would be read as extra details.
4. `html.unescape` turns `&amp;` into `&`.

`wordcount` is in the reply too, but we don't use it. The full reply is saved, so nothing is lost.

**Trap: remove the tags first, then unescape.** Some hints contain a *written* `<`, sent as `&lt;`. If you unescape first, it becomes a real `<`, and the text behind it can be removed as if it were a tag:

```python
import html
import re

hint = "Bake if 5 &lt; 6 and 7 &gt; 6"
print(html.unescape(re.sub(r"<[^>]+>", "", hint)))
print(re.sub(r"<[^>]+>", "", html.unescape(hint)))
```
```text
Bake if 5 < 6 and 7 > 6
Bake if 5  6
```

The second line lost half the sentence. No test checks this order, so be careful if you change it.

**Why a function of its own?** You can try it on one item, as we just did, without any searching. The rejected alternative is doing all this inside `search`, where it would hide the five steps.

### Group 3: `search`, the start

*Question: what do we ask, and what goes in the diary?*

```python
def search(
    query: str,
    run_dir: Path,
    *,
    client: httpx.Client,
    reason: str,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
    max_results: int = 10,
) -> list[SearchResult]:
    """Ask Wikipedia's search which pages match `query`; save the reply and trace it.

    An empty list means nothing matched. An error reply raises RuntimeError.
    """
```

- `query` is the words you're looking for.
- `max_results` is the only setting with an ordinary default: at most 10 results.
- **Remember to pass `wait_seconds=5.0` here,** and not 2. Wikipedia's search has a stricter rule than its pages (lecture 03, section 6).
- There's no `allowed_domains`. This function only ever visits one address, and that's written at the top of the file.

```python
    def trace(decision: str, outputs: dict[str, Any]) -> None:
        write_trace_event(
            run_dir,
            step="search",
            decided_by="code",
            decision=decision,
            reason=reason,
            inputs={"query": query, "max_results": max_results},
            outputs=outputs,
        )
```

This is the diary shortcut you know from `fetch` and `read`.

### Group 4: have we asked this before?

*Question: do we already have the answer?*

```python
    # 1. Look for a saved reply. The fingerprint covers everything we would send.
    params: dict[str, str | int] = {
        "action": "query",
        "list": "search",
        "format": "json",
        "srsearch": query,
        "srlimit": max_results,
    }
    fingerprint = hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()
    saved_file = run_dir / "search" / f"{fingerprint}.json"
```

`params` is the question, in the form that Wikipedia understands:

| Detail | Meaning |
|---|---|
| `action`: `query` | "I want to look something up" |
| `list`: `search` | "Give me a list of search results" |
| `format`: `json` | "Answer in JSON" |
| `srsearch` | The words |
| `srlimit` | At most this many |

The *whole* question gets a fingerprint, as in `call_llm`. **Trap:** use only the words, and "bread, 3 results" and "bread, 10 results" would share one saved answer.

```python
    replayed = saved_file.exists()
    if replayed:
        reply = json.loads(saved_file.read_text(encoding="utf-8"))["response"]
```

- `replayed` is `True` or `False`. We keep it, because step 5 needs it for the diary.
- The saved file holds the question *and* the reply. `["response"]` takes out the reply.

### Group 5: asking

*Question: did we get a real answer?*

```python
    else:
        # 2. Ask politely.
        response = polite_get(
            client, WIKIPEDIA_API, params=params, wait_seconds=wait_seconds, sleep=sleep
        )

        # 3. Check it. Wikipedia can report an error inside a reply with status 200.
        if response.status_code != 200:
            trace("search failed", {"status": response.status_code})
            raise RuntimeError(f"Search got status {response.status_code} for {query!r}")
        reply = response.json()
        if "error" in reply:
            trace("search failed", {"error": reply["error"]})
            raise RuntimeError(f"Search error for {query!r}: {reply['error']}")
```

**Slowly.**

1. `polite_get` waits, then asks. `params=params` lets `httpx` write the question into the address safely, even if it contains `&`.
2. **First check: the delivery.** Any status except 200 is a failure.
3. `response.json()` turns the text of the reply into Python dictionaries and lists.
4. **Second check: the contents.** `"error" in reply` asks "is there a key called `error`?" It's like a parcel that arrived safely, with a note inside: "Sorry, we couldn't find your order."
5. `{query!r}` puts the words in the message with quotes around them, so you can also see an empty search or a stray space.

**Why do the checks come in this order?** A 429 reply may not contain any JSON. Reading it as JSON first would fail with a confusing `JSONDecodeError`.

```python
        # 4. Save it, only now that we know it is a real answer.
        saved_file.parent.mkdir(parents=True, exist_ok=True)
        saved_file.write_text(
            json.dumps({"request": params, "response": reply}, indent=2), encoding="utf-8"
        )
```

- Saving comes **after** the checks. A saved error would come back every time you ask again.
- We save the question too. The file's name is only a fingerprint, so without the question you couldn't tell what the file is about.
- **Why save the full reply, and not our tidy list?** That's the rejected alternative. If you improve `make_result` later, it can work on the full reply again, without asking Wikipedia.

### Group 6: the tidy list

*Question: what do we hand back?*

```python
    # 5. Make the results. An empty list is a real answer: nothing matched.
    results = [make_result(item) for item in reply["query"]["search"]]
    trace(
        "used the saved search" if replayed else "searched",
        {"urls": [result.url for result in results]},
    )
    return results
```

- `reply["query"]["search"]` is the list inside Wikipedia's reply. Each item becomes a `SearchResult`.
- If nothing matched, that list is empty, and so is ours. No special code is needed.
- This part runs for a new reply *and* a saved one. So both are tidied in exactly the same way.
- The diary gets the addresses we found. Later you can see which pages were on offer, and which one was chosen.

### What this file does *not* do

- **It doesn't search the whole web.** Only the English Wikipedia.
- **It doesn't judge the results.** They come in Wikipedia's order.
- **It doesn't get more than one list.** If there are thousands of matches, you see the first `max_results`.
- **It doesn't correct your spelling.** You get what Wikipedia finds for your words.
- **It doesn't write in the diary if the connection fails,** or if a reply with status 200 isn't JSON. You'd see that error directly.
- **Don't quote the snippet.** It's cut off, and we've changed it.

## 3. Run it yourself

All 35 tests of this section should pass now:

```bash
.venv/bin/python -m pytest tests/test_web.py -q
```

Then run the whole chain on a pretend Wikipedia. Start Python with `.venv/bin/python`:

```python
import json
from pathlib import Path
import httpx
from MindMap.schema import SourceType
from MindMap.tools.fetch import fetch
from MindMap.tools.read import read
from MindMap.tools.search import search

ARTICLE = """<html><head><title>Bread</title></head><body><nav><a href="/">Menu</a></nav>
<article><p>Bread is a food made from flour and water. People have baked it for a very long time.</p>
<p>The dough is often left to rise before it goes into a hot oven.</p></article></body></html>"""
FOUND = {"query": {"search": [
    {"title": "Bread", "snippet": 'A <span class="searchmatch">bread</span> page'},
    {"title": "Sourdough bread", "snippet": "Another page"},
]}}

def pretend_wikipedia(request):
    print("knock:", request.url.path)
    if request.url.path == "/w/api.php":
        return httpx.Response(200, json=FOUND)
    if request.url.path == "/robots.txt":
        return httpx.Response(200, text="User-agent: *\nDisallow: /w/")
    return httpx.Response(200, html=ARTICLE)

visitor = httpx.Client(
    transport=httpx.MockTransport(pretend_wikipedia),
    headers={"User-Agent": "MindMapperBot/0.0"},
)
run_dir = Path("runs/practice-search")

results = search("bread", run_dir, client=visitor, reason="find pages", wait_seconds=0)
print([result.title for result in results])

page = fetch(results[0].url, run_dir, client=visitor, allowed_domains=["en.wikipedia.org"],
             reason="best match", wait_seconds=0)
clean = read(page, run_dir, trust_tier=2, source_type=SourceType.REFERENCE, reason="need the text")
print(clean.text)
print("Source:", clean.source.title, clean.source.url)

for line in (run_dir / "trace.jsonl").read_text().splitlines():
    event = json.loads(line)
    print(event["step"], "|", event["decision"], "|", event["reason"])
```
```text
knock: /w/api.php
['Bread', 'Sourdough bread']
knock: /robots.txt
knock: /wiki/Bread
Bread is a food made from flour and water. People have baked it for a very long time.
The dough is often left to rise before it goes into a hot oven.
Source: Bread https://en.wikipedia.org/wiki/Bread
search | searched | find pages
fetch | downloaded the page | best match
read | cleaned the page | need the text
```

Read the last three lines aloud. They tell you what happened, in which order, and why. That's the "no black boxes" promise at work.

Predict first (optional):
1. If you run the same search again, what will the diary say?
2. If you search with `max_results=3`, is there a new knock?
3. The sign says `Disallow: /w/`, and we visited `/w/api.php`. Why did nothing stop us?

Answers: (1) `used the saved search`, and there's no knock. (2) Yes, because it's a different question. (3) `search` doesn't read the sign. It follows the API's own rules instead. That was your decision, and the reasons are in lecture 03, section 6, and in `DECISIONS.md`.

## 4. Experiment (optional)

Put each change back afterwards.

1. In `make_result`, remove `quote(...)` but keep what's inside it. Which test fails?
2. Move step 4 above the `if "error"` check. What goes wrong?
3. Give `hashlib` only the words: `query.encode()`. Which test notices?

Answers:
1. `test_special_characters_in_titles_are_escaped`.
2. The second failed search uses the saved error, and stops with `KeyError: 'query'`.
3. `test_same_search_is_replayed`. A search for 3 results gets the saved list for 10.

## 5. Explain-back checklist

- [ ] I can say what `search` gives back, and what it doesn't.
- [ ] I can explain the two checks on a reply, and why the second is needed.
- [ ] I can say why "nothing found" isn't an error.
- [ ] I can say why the reply is saved after the checks.
- [ ] I can say why the number of results is part of the fingerprint.
- [ ] I can follow one topic from `search` to `fetch` to `read`, and say what is passed on each time.

Docs: [Wikipedia's search](https://www.mediawiki.org/wiki/API:Search) · [quote](https://docs.python.org/3/library/urllib.parse.html#urllib.parse.quote) · [html.unescape](https://docs.python.org/3/library/html.html) · [re.sub](https://docs.python.org/3/library/re.html#re.sub)
