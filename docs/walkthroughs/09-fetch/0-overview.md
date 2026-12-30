# Walkthrough 09: fetching a page (`fetch.py`)

*Before this: [Walkthrough 08, the web manners](../08-web/0-overview.md) · After this: [Walkthrough 10, reading a page](../10-read/0-overview.md) · [Reading guide](../../README.md)*

Covers `src/MindMap/tools/fetch.py`. Read [walkthrough 08](../08-web/0-overview.md) first. The ideas are in lecture 03, sections 5.2 to 5.11, and the tests are groups 2 to 4 and 7 in [walkthrough 12](../12-web-tests/0-overview.md).

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a stop or an error.

## 1. Purpose and big picture

### The whole idea in one minute

You're collecting recipes from your neighbours. You've been given **one address**. `fetch` is that one visit, done properly:

1. Is this house on my list?
2. Do I already have a photo of this page at home?
3. Does the sign on the gate allow it?
4. Pause, knock, and ask for the page. Did I really get it?
5. Photograph it, label the photo, and write in the diary.

```mermaid
flowchart TD
    f1{"<b>1.</b> Is the site<br/>on the list?"}:::work
    f1 -->|no| fail["Diary line,<br/>RuntimeError"]:::bad
    f1 -->|yes| f2{"<b>2.</b> Is the page<br/>already saved?"}:::work
    f2 -->|yes| again["Diary line,<br/>the saved label"]:::good
    f2 -->|no| f3{"<b>3.</b> Does robots.txt<br/>allow it?"}:::work
    f3 -->|no| fail
    f3 -->|yes| f4{"<b>4.</b> Ask politely.<br/>Status 200?"}:::work
    f4 -->|no| fail
    f4 -->|yes| f5["<b>5.</b> Save page, then label,<br/>diary line, the label"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The order matters. **Steps 1 and 2 cost nobody anything, so they come first.** Only steps 3 and 4 can disturb a neighbour.

| In the story | In the code |
|---|---|
| The address | `url` |
| Your list of houses | `allowed_domains` |
| Reading the sign | `allowed_by_robots` |
| Pause and knock | `polite_get`, from `web.py` |
| The photo | `raw/<fingerprint>.html` |
| The label on the photo | `FetchedPage`, saved as `raw/<fingerprint>.json` |
| The diary | `trace.jsonl` |

**What comes out** is the label, not the page itself. `read` uses the label to find the photo.

## 2. Block by block

### First, two pieces of Python this file uses

**1. A function inside a function.** Suppose you write many notes that all begin the same way:

```python
def visit(house):
    def note(what):
        print(house, "-", what)

    note("knocked")
    note("got the recipe")

visit("number 7")
```
```text
number 7 - knocked
number 7 - got the recipe
```

`note` lives inside `visit`, and it can see `house` without being given it. You only write the part that changes. (The technical name is a **closure**.)

**2. `a <= x < b` checks two things at once.** It reads like maths: "x is at least a, and less than b".

```python
for code in [399, 404, 500]:
    print(code, 400 <= code < 500)
```
```text
399 False
404 True
500 False
```

### Group 1: the top of the file

*Question: what do we need, and what does the label look like?*

```python
"""Tool: fetch (section 03). Downloads one page, politely, and saves it as it arrived.

Spec: docs/lectures/03-getting-pages/0-overview.md, section 7. Tests: tests/test_web.py, groups 2 to 4 and 7.
"""
import datetime
import hashlib
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from pydantic import BaseModel

from MindMap.tools.web import polite_get
from MindMap.trace import write_trace_event
```

| Import | What we use it for |
|---|---|
| `datetime` | The time on the label |
| `hashlib` | The fingerprint that becomes the file name |
| `time` | The default way to pause |
| `Callable`, `Any`, `Path` | Labels for inputs, and file locations |
| `urlsplit` | Taking an address apart |
| `RobotFileParser` | Reading the sign on the gate |
| `httpx`, `BaseModel` | The visitor, and the form for the label |
| `polite_get` | Our own pause and knock |
| `write_trace_event` | Our own diary, from section 02 |

The three blocks are Python's own tools, then other people's libraries, then our own code.

```python
class FetchedPage(BaseModel):
    """The label for one saved page: where it came from, when, and where the copy is."""

    url: str
    fetched_at: datetime.datetime
    raw_file: str  # relative to the run folder, such as "raw/3f2a....html"
```

- Three required boxes. A photo without an address or a time can't get a label.
- **Why this way.** The rejected alternative is putting the whole page in here too. Then every label would carry around a full page. The label only says where the page is.

### Group 2: reading the sign

*Question: may we visit this page?*

**The inputs**

```python
def allowed_by_robots(
    url: str,
    run_dir: Path,
    *,
    client: httpx.Client,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
) -> bool:
    """Say whether the site's robots.txt lets us fetch `url`. Asks each site once per run."""
```

It answers `True` or `False`. It never raises an error of its own, because "no" is a normal answer here. `fetch` decides what to do about it.

**Whose sign, and do we have it already?**

```python
    parts = urlsplit(url)
    saved_rules = run_dir / "robots" / f"{parts.netloc}.txt"
```

- `urlsplit` takes the address apart. From `https://recipes.example/bread`, `parts.scheme` is `https`, and `parts.netloc` is `recipes.example`.
- `netloc` is the site's name, plus a port number if the address has one. (A port is like a flat number at the same house.)
- There's one file per site, for example `robots/recipes.example.txt`. All of that site's pages share it.

**Getting the sign**

```python
    if not saved_rules.exists():
        robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
        reply = polite_get(client, robots_url, wait_seconds=wait_seconds, sleep=sleep)
        if reply.status_code == 200:
            rules = reply.text
        elif 400 <= reply.status_code < 500 and reply.status_code != 429:
            rules = ""  # the site has no robots.txt, so it has no rules
        else:
            return False  # there may be rules we can't see, so stay away
        saved_rules.parent.mkdir(parents=True, exist_ok=True)
        saved_rules.write_text(rules, encoding="utf-8")
```

**Slowly.**

1. We only go in here if the sign isn't saved yet.
2. The sign is always at `/robots.txt`. We ask for it politely, because this is a visit too.
3. Then there are three possible answers:

```mermaid
flowchart TD
    ask["Ask for robots.txt"]:::work --> code{"What did<br/>they say?"}:::work
    code -->|200| yes["Here's the sign.<br/>Save it"]:::good
    code -->|"404 and similar"| none["There's no sign.<br/>Save an empty one"]:::good
    code -->|"429, 500, a redirect..."| fog["We can't see it.<br/>Answer False"]:::bad
    yes --> check["Read the saved sign"]:::work
    none --> check
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

- **Why save an empty sign?** So that we remember "there isn't one", and don't ask again for the next page.
- **Why isn't the third case saved?** Because the trouble may be over soon. `return False` leaves the function at once, so the two saving lines aren't reached. Next time, we ask again.
- **Trap.** We're stricter than the standard in two places. It would let us in after a 429, and it says to follow a redirect to the sign. We do neither. The worst that can happen is that we miss a page.

**Reading the sign**

```python
    parser = RobotFileParser()
    parser.parse(saved_rules.read_text(encoding="utf-8").splitlines())
    return parser.can_fetch(client.headers["User-Agent"], url)
```

1. Make a reader.
2. Give it the saved sign. `.splitlines()` cuts the text into lines, because `parse` wants a list. This runs even for an empty sign, since a reader that was never given anything answers "no" to everything.
3. Ask: may *this visitor* open *this page*? The name comes from the badge on the client, so the two can't disagree.

A sign can speak to one visitor by name. The reader looks at the part before the `/`:

```python
from urllib.robotparser import RobotFileParser

sign = RobotFileParser()
sign.parse(["User-agent: MindMapperBot", "Disallow: /", "", "User-agent: *", "Disallow: /private/"])
print(sign.can_fetch("MindMapperBot/0.0 (our page)", "https://recipes.example/bread"))
print(sign.can_fetch("SomeoneElse/1.0", "https://recipes.example/bread"))
```
```text
False
True
```

That neighbour is asking *us* to stay away, and everyone else is welcome. Because we use an honest name, they can do that, and we listen.

### Group 3: `fetch`, the start

*Question: what do we need for one visit?*

```python
def fetch(
    url: str,
    run_dir: Path,
    *,
    client: httpx.Client,
    allowed_domains: list[str],
    reason: str,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
) -> FetchedPage:
    """Download one page, save it exactly as it arrived, label it and trace it.

    Refuses (RuntimeError) a site that is not in `allowed_domains`, a page robots.txt
    closes to us, and any reply other than 200.
    """
```

- `url` is the one page, and `run_dir` is where to save it.
- `reason` goes in the diary: *why* do we want this page?
- The other inputs are the visitor, your list, and how to pause.

**A shortcut for the diary**

```python
    def trace(decision: str, outputs: dict[str, Any]) -> None:
        write_trace_event(
            run_dir,
            step="fetch",
            decided_by="code",
            decision=decision,
            reason=reason,
            inputs={"url": url},
            outputs=outputs,
        )
```

- This is the function-inside-a-function from the start of this part. It sees `run_dir`, `reason` and `url` by itself.
- `fetch` can end in five ways, and each needs a diary line. Only two things change: what was decided, and what came out.
- **Why this way.** The rejected alternative is writing out all eight lines five times. The five steps would then be hard to see between them.

### Group 4: the free checks

*Question: can we stop, or finish, without disturbing anyone?*

**Step 1: the list**

```python
    # 1. Only visit sites on the list. Compare the whole site name, not a piece of the address.
    if urlsplit(url).hostname not in allowed_domains:
        trace("refused: the site is not on the list", {})
        raise RuntimeError(f"Site not in allowed_domains: {url}")
```

- `.hostname` is only the house: `elsewhere.example`, whatever else is in the address.
- `not in` compares it with whole items in the list. So `recipes.example.elsewhere.example` doesn't get through.
- First the diary, then the error. After `raise`, nothing else in the function runs.
- **Trap.** The match is exact. `www.recipes.example` is a different name from `recipes.example`. If you want both, list both.

**Step 2: the photos at home**

```python
    # 2. Look for a saved copy. The label is saved last, so it proves the page is complete.
    fingerprint = hashlib.sha256(url.encode()).hexdigest()
    label_file = run_dir / "raw" / f"{fingerprint}.json"
    if label_file.exists():
        page = FetchedPage.model_validate_json(label_file.read_text(encoding="utf-8"))
        trace("used the saved page", {"raw_file": page.raw_file})
        return page
```

1. The address becomes a fingerprint, as in `call_llm`. The same address always gives the same file name.
2. We look for the **label**, not the photo. Step 5 explains why.
3. `model_validate_json` turns the saved text back into a `FetchedPage`, and checks it on the way in. The time on it is the *original* time.
4. `return page` ends the visit here. The sign isn't read and nobody is disturbed.

**Why does the list come before the photos?** Suppose you take a site off your list. Then even its saved pages are refused, which is what you'd expect from a list.

### Group 5: the visit

*Question: did we really get the page?*

**Step 3: the sign**

```python
    # 3. Ask robots.txt.
    if not allowed_by_robots(
        url, run_dir, client=client, wait_seconds=wait_seconds, sleep=sleep
    ):
        trace("refused: robots.txt closes this page or could not be read", {})
        raise RuntimeError(f"Not allowed by robots.txt: {url}")
```

- `allowed_by_robots` says yes or no, and here we act on it.
- The diary line names both possible causes, because `False` can mean either. To see which one it was, look in the `robots` folder. If the site's file is there, the sign said no. If it isn't, we couldn't read it.

**Step 4: knock**

```python
    # 4. Download the page. Only 200 means that we have all of it.
    reply = polite_get(client, url, wait_seconds=wait_seconds, sleep=sleep)
    if reply.status_code != 200:
        trace("got no page", {"status": reply.status_code})
        raise RuntimeError(f"Status {reply.status_code} instead of 200: {url}")
```

- `!= 200` covers everything else in one go: moved, not found, too often, broken, and codes we've never heard of.
- The status goes in the diary, so tomorrow you can still see *why* there's no page.
- Nothing is saved, so you can simply try again later.
- **Why this way.** The rejected alternative is `reply.raise_for_status()`, which `httpx` offers. It would stop the run before we've written in the diary.

### Group 6: bringing it home

*Question: how do we store it so that we can trust it later?*

```python
    # 5. Save the page first and its label last, then trace it.
    page = FetchedPage(
        url=url,
        fetched_at=datetime.datetime.now(datetime.UTC),
        raw_file=f"raw/{fingerprint}.html",
    )
    label_file.parent.mkdir(parents=True, exist_ok=True)
    (run_dir / page.raw_file).write_bytes(reply.content)
    label_file.write_text(page.model_dump_json(), encoding="utf-8")
    trace("downloaded the page", {"status": reply.status_code, "raw_file": page.raw_file})
    return page
```

**Slowly.**

1. Fill in the label: the address, the time now in UTC, and where the photo will be.
2. Make the `raw` folder if it isn't there yet. `label_file.parent` is the folder that the label goes in.
3. `write_bytes(reply.content)` saves the page exactly as it came. No letters are guessed.
4. `model_dump_json()` turns the label into text, and we save it next to the photo.
5. Write in the diary, and hand back the label.

**Trap: don't swap the two saving lines.** Suppose the computer stops between them. With the photo first, there's a photo without a label. Step 2 finds no label next time, and simply fetches the page again. With the label first, there's a label for a photo that doesn't exist, and step 2 would trust it. A test guards this order: promise 26 in [walkthrough 12](../12-web-tests/0-overview.md).

### What this file does *not* do

- **It doesn't clean the page.** That's `read`.
- **It doesn't choose the page.** That's `search`, or you, or later the agent.
- **It doesn't write in the diary when the connection itself fails.** `httpx` raises its own error, and the run stops there.
- **It doesn't check that the page is HTML.** A PDF would be saved with a name ending in `.html`. `read` would then most likely find no text and say so.
- **It doesn't see that two addresses are the same page.** `/bread` and `/bread#baking` get two photos.
- **It doesn't count pages.** `max_pages` is for section 08.
- **It misses some `robots.txt` rules,** because Python's reader does. See lecture 03, section 5.5.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest tests/test_web.py -q
```

Then try a visit to a pretend house. Start Python with `.venv/bin/python`, and paste these pieces one at a time:

```python
import json
from pathlib import Path
import httpx
from MindMap.tools.fetch import fetch

pages = {
    "/robots.txt": "User-agent: *\nDisallow: /private/",
    "/bread": "<p>Flour and water.</p>",
}

def neighbour(request):
    print("knock:", request.url.path)
    if request.url.path in pages:
        return httpx.Response(200, text=pages[request.url.path])
    return httpx.Response(404)

visitor = httpx.Client(
    transport=httpx.MockTransport(neighbour),
    headers={"User-Agent": "MindMapperBot/0.0"},
)
run_dir = Path("runs/practice-fetch")

def visit(address):
    try:
        page = fetch(address, run_dir, client=visitor, allowed_domains=["recipes.example"],
                     reason="practice", wait_seconds=0)
        print("saved in", page.raw_file[:12] + "...")
    except RuntimeError as error:
        print("RuntimeError:", error)
```

Now five visits:

```python
visit("https://recipes.example/bread")
visit("https://recipes.example/bread")
visit("https://recipes.example/private/diary")
visit("https://recipes.example/cake")
visit("https://elsewhere.example/bread")
```
```text
knock: /robots.txt
knock: /bread
saved in raw/9cafe036...
saved in raw/9cafe036...
RuntimeError: Not allowed by robots.txt: https://recipes.example/private/diary
knock: /cake
RuntimeError: Status 404 instead of 200: https://recipes.example/cake
RuntimeError: Site not in allowed_domains: https://elsewhere.example/bread
```

And the diary tells the same story:

```python
for line in (run_dir / "trace.jsonl").read_text().splitlines():
    event = json.loads(line)
    print(event["decision"], event["outputs"].get("status", "-"))
```
```text
downloaded the page 200
used the saved page -
refused: robots.txt closes this page or could not be read -
got no page 404
refused: the site is not on the list -
```

Predict first (optional):
1. Why does the second visit to `/bread` make no knocks at all?
2. Why does `/cake` knock once, and not twice?
3. How many files are in `runs/practice-fetch/raw/`?

Answers: (1) The page is saved, so step 2 ends the visit. (2) The sign was saved on the first visit. (3) Two: one photo and one label. The failed visits left nothing there.

If you run the five visits again, there's no knock for `/bread`, because its page is still saved. To start fresh, use another folder name.

## 4. Experiment (optional)

Put each change back afterwards.

1. In step 1, change `urlsplit(url).hostname not in allowed_domains` to `"recipes.example" not in url`. Which addresses get through?
2. In step 5, swap the two saving lines. What do the tests say?
3. In `allowed_by_robots`, remove the line with `parser.parse(...)`. What happens?

Answers:
1. The two that only *look* right. Two more tests fail.
2. One more test fails, `test_interrupted_save_leaves_no_label`. It pretends that the disk is full, and finds a label without a page.
3. The reader refuses every page, and 12 more tests fail. If you ever see *everything* refused, look here first.

## 5. Explain-back checklist

- [ ] I can name the five steps in order, using the street.
- [ ] I can say why the free checks come first.
- [ ] I can explain the three answers to "where is your sign?"
- [ ] I can say why "no sign" is saved, but "can't read it" isn't.
- [ ] I can say why the label is saved last, and what goes wrong otherwise.
- [ ] I can say how many knocks a second visit makes, and why.
- [ ] I can name two things this file does not do.

Docs: [robotparser](https://docs.python.org/3/library/urllib.robotparser.html) · [urlsplit](https://docs.python.org/3/library/urllib.parse.html) · [robots.txt standard](https://www.rfc-editor.org/rfc/rfc9309.html) · [Pydantic and JSON](https://docs.pydantic.dev/latest/concepts/json/)
