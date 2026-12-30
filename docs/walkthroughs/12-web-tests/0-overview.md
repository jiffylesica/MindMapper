# Walkthrough 12: the section 03 tests

*Before this: [Walkthrough 11, searching](../11-search/0-overview.md) · After this: [Lecture 04, Extraction](../../lectures/04-extraction/0-overview.md) · [Reading guide](../../README.md)*

Covers `tests/test_web.py`, and the functions it tests in `src/MindMap/tools/` (`web.py`, `search.py`, `fetch.py`, `read.py`). Read lecture 03 first.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a failure.

## 1. Purpose and big picture

### The whole idea in one minute

In lecture 03, a visitor goes from house to house collecting recipes. You're about to train that visitor. Would you send them to real neighbours on the first day? If they knock forty times, or walk past the "please stay out" sign, it's your name they give.

So you practise at home first. **You build a pretend street.** It has one house, with a sign and a bread recipe. A friend stands behind the door and notes every knock. Afterwards you compare: "Did they read the sign first? Did they wait? Is the photo sharp and labelled?"

**The visitor is the code being tested. The pretend street is `PretendWeb`.**

```mermaid
flowchart TD
    test["<b>A test</b><br/>one thing to check"]:::input --> code["<b>Your code</b><br/>the visitor"]:::work
    code <-->|instead of the internet| street["<b>PretendWeb</b><br/>the pretend street"]:::input
    street --> knocks["Notes: every request<br/>and every wait"]:::input
    code --> files["Files in a<br/>temporary folder"]:::input
    knocks --> check{"Is everything<br/>as promised?"}:::work
    files --> check
    check -->|yes| pass["Passed"]:::good
    check -->|no| fail["Failed"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| In the story | In the code |
|---|---|
| The visitor | `search`, `fetch`, `read` |
| The pretend street | `PretendWeb` |
| The house | `recipes.example` |
| The recipe page | `BREAD_HTML` |
| The sign on the gate | `ROBOTS` |
| The list of knocks | `web.requests` |
| The list of waits | `web.waits` |
| An empty drawer for each practice | `tmp_path` |

Addresses ending in `.example` are reserved for examples, so they can never be someone's real website.

### The 35 checks at a glance

There are 27 promises. Some are tried several times with different values, which makes 35 tests. The stages are the build order in lecture 03, section 7.

| Group | What it checks | Tests | Passes from stage |
|---|---|---|---|
| 1 | Manners | 2 | A |
| 2 | Fetching and saving | 4 | B, except one at C |
| 3 | Never asking twice | 2 | C and D |
| 4 | Staying where we're welcome | 13 | B and C |
| 5 | Reading | 5 | E |
| 6 | Searching | 7 | F |
| 7 | Being interrupted | 1 | B |

All four files are written, and all 35 tests pass.

## 2. Block by block

### First, three pieces of Python these files use

You know `|`, `**`, `[x] = ...`, `Callable` and `parametrize` from [walkthrough 07](../07-llm-tests/0-overview.md). Three things are new.

**1. `waits.append` without brackets hands over the *action* of adding to a list.**

```python
waits = []
note = waits.append
note(2.0)
note(2.0)
print(waits)
```
```text
[2.0, 2.0]
```

`waits.append` is a function that belongs to that one list. Whatever someone passes to it lands in your list. The tests pass it as `sleep`, so each wait is noted and no time is lost.

**2. A function taken from an object remembers its object.**

```python
class Doorbell:
    def __init__(self):
        self.rings = 0

    def ring(self):
        self.rings += 1

bell = Doorbell()
press = bell.ring
press()
press()
print(bell.rings)
```
```text
2
```

We called `press()`, and `bell` still counted. `PretendWeb` uses this. It gives its own `answer` function to `httpx`, and so it hears about every request.

**3. `.get(key, other)` looks something up, with a fallback.**

```python
cupboard = {"bread": "a loaf"}
print(cupboard.get("bread", "we don't have that"))
print(cupboard.get("cake", "we don't have that"))
```
```text
a loaf
we don't have that
```

That's how the pretend street answers 404 for a page it doesn't have.

### Group 0: the shape of the code being tested

*Question: what goes in, and what comes out?* The inputs and outputs are decided. A function that ends in `raise NotImplementedError` is "not written yet".

#### `web.py`

This file is written now. Its insides are explained in [walkthrough 08](../08-web/0-overview.md).

```python
"""Shared web manners for the search and fetch tools (section 03).

Spec: docs/lectures/03-getting-pages/0-overview.md, section 7. Tests: tests/test_web.py, group 1.
"""
import time
from collections.abc import Callable

import httpx


def make_client(user_agent: str) -> httpx.Client:
    """Return the real web client: it says who we are and gives up after 20 seconds of silence."""
    return httpx.Client(headers={"User-Agent": user_agent}, timeout=20.0)


def polite_get(
    client: httpx.Client,
    url: str,
    *,
    params: dict[str, str | int] | None = None,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
) -> httpx.Response:
    """Wait, then make one GET request. Every request the app makes to a website goes through here."""
    sleep(wait_seconds)
    return client.get(url, params=params)
```

- `httpx` is the library that makes requests. `time` comes with Python, and `time.sleep` pauses the program.
- `make_client` is for real runs. The tests make their own pretend client.
- `params: ... | None = None` means "extra details, if there are any". `dict[str, str | int]` is a dictionary whose values are text or whole numbers.
- `Callable[[float], None]` means "a function that takes a number and returns nothing". That's the waiting. The default, `time.sleep`, really waits. A test passes in something that doesn't.
- **Why a file of its own?** Both `search` and `fetch` need manners. The rejected alternative is writing the waiting twice. One day you'd change one and forget the other.

#### `search.py`

This file is written now. Here are its addresses, its result and the first lines of its main function. The insides are explained in [walkthrough 11](../11-search/0-overview.md).

```python
WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
WIKIPEDIA_PAGE = "https://en.wikipedia.org/wiki/"


class SearchResult(BaseModel):
    """One page that might be worth fetching."""

    title: str
    url: str
    snippet: str
```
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

- The two capitalised names are fixed addresses. The first is where we ask. The second is the start of every article's address.
- `SearchResult` is a Pydantic form with three required boxes.
- `run_dir` is where to save, and `reason` goes in the diary. Everything after the lone `*` must be named.
- **Why this way.** It returns `SearchResult` objects. The rejected alternative is returning Wikipedia's own reply. Then every later stage would need to know Wikipedia's format, and a new search provider would break them all.

#### `fetch.py`

This file is written now. Here are its label and the first lines of its two functions. The insides are explained in [walkthrough 09](../09-fetch/0-overview.md).

```python
class FetchedPage(BaseModel):
    """The label for one saved page: where it came from, when, and where the copy is."""

    url: str
    fetched_at: datetime.datetime
    raw_file: str  # relative to the run folder, such as "raw/3f2a....html"
```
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

- `FetchedPage` is the label on the photo. `raw_file` is written *relative to the run folder*, so you can move the whole folder and the label stays true.
- `datetime.datetime` looks odd. The first word is the toolbox, and the second is the tool: a date with a time.
- `allowed_by_robots` is separate, so you can try it alone. No test calls it directly. Group 4 checks it through `fetch`.
- `allowed_domains` is passed in, like the prices in `call_llm`. The function doesn't read the config itself.
- **Why return a `FetchedPage`?** The rejected alternative, which was in the first stub, is returning only the file's location. Then the address and time would travel separately, and could get mixed up.

#### `read.py`

This file is written now. Here are its result and the first lines of its function. The insides are explained in [walkthrough 10](../10-read/0-overview.md).

```python
class CleanPage(BaseModel):
    """The readable text of one page, together with its source."""

    source: Source
    text: str
    clean_file: str  # relative to the run folder, such as "clean/3f2a....txt"
```
```python
def read(
    page: FetchedPage,
    run_dir: Path,
    *,
    trust_tier: int,
    source_type: SourceType,
    reason: str,
) -> CleanPage:
    """Turn a saved page into clean text plus its source. Never uses the network.

    Raises RuntimeError if no readable text is found.
    """
```

- There's no `client` here. **A function that isn't given a client has nothing to knock with.** Its first lines already tell you that `read` works alone.
- `CleanPage` holds a `Source` from lecture 01, so the text can't travel without its label.
- `trust_tier` and `source_type` are your judgement, so they're passed in.
- **Trap.** `SearchResult`, `FetchedPage` and `CleanPage` inherit from plain `BaseModel`, so extra fields are ignored. `Source` is strict, so extra fields are refused.

### The practice street

#### Imports

```python
"""Acceptance tests for section 03: search, fetch and read. No network: the website is pretend."""
import json
from pathlib import Path

import httpx
import pytest

from MindMap.schema import SourceType
from MindMap.tools.fetch import fetch
from MindMap.tools.read import read
from MindMap.tools.search import search
from MindMap.tools.web import make_client, polite_get
```

`json` reads the diary, `Path` is needed for promise 26, `httpx` makes the pretend street, and `pytest` runs the tests. The rest is the code being tested.

#### The things on the street

```python
SITE = "https://recipes.example"
BREAD_URL = f"{SITE}/bread"
BREAD_HTML = """<html><head><title>Simple bread</title></head><body>
<nav><a href="/">Home</a> <a href="/shop">Shop</a></nav>
<main><article><h1>Simple bread</h1>
<p>Bread needs flour, water, salt and yeast. The yeast makes the dough rise.</p>
<p>Bake the loaf for thirty minutes, until the crust is brown.</p></article></main>
<footer>Buy our aprons!</footer></body></html>"""
ROBOTS = "User-agent: *\nDisallow: /private/\n"
SEARCH_REPLY = {
    "query": {
        "search": [
            {"title": "Sourdough bread", "snippet": 'A <span class="searchmatch">bread</span> &amp; more'},
            {"title": "Bread", "snippet": "A staple food"},
        ]
    }
}
```

- `BREAD_HTML` has a title, a menu (`nav`), the recipe (`article`) and a footer. `read` should keep only the recipe.
- `ROBOTS` is the sign: everyone may look around, except in `/private/`.
- `SEARCH_REPLY` copies the *shape* of Wikipedia's reply, shortened. The first snippet has a tag and an `&amp;` in it on purpose.

#### `PretendWeb`

```python
class PretendWeb:
    """Stands in for the internet: holds a few pages and remembers every request."""

    def __init__(self, pages=None):
        self.pages = {
            "/robots.txt": httpx.Response(200, text=ROBOTS),
            "/bread": httpx.Response(200, html=BREAD_HTML),
            "/w/api.php": httpx.Response(200, json=SEARCH_REPLY),
        } | (pages or {})
        self.requests = []
        self.waits = []
        self.client = httpx.Client(
            transport=httpx.MockTransport(self.answer),
            headers={"User-Agent": "MindMapper/0.0 (test)"},
        )

    def answer(self, request):
        self.requests.append(request)
        return self.pages.get(request.url.path, httpx.Response(404))

    def paths(self):
        return [request.url.path for request in self.requests]
```

**Slowly.**

1. `self.pages` is what the street has: a sign, a bread page and a search service. `| (pages or {})` lets a test add or replace something. `pages or {}` means "or nothing, if no pages were given".
2. `self.requests` and `self.waits` start empty. They're the friend's notes.
3. `self.client` is an ordinary `httpx` client with one part swapped. `MockTransport(self.answer)` sends each request to our `answer` function, and nothing reaches the internet.
4. `answer` notes the request, looks up the path, and replies. An unknown path gets a 404.
5. `paths()` gives a short version of the notes, such as `["/robots.txt", "/bread"]`.

**Trap.** The street looks only at the *path*. It would answer for any house, even `elsewhere.example`. That's on purpose. If your code visits a forbidden house, it gets an answer, and the notes show it.

**Why this way.** The rejected alternative is testing against real websites. Those tests would be slow, would fail without internet, and would bother people.

#### Four shortcuts

```python
def get_page(web, run_dir, url=BREAD_URL):
    return fetch(
        url,
        run_dir,
        client=web.client,
        allowed_domains=["recipes.example"],
        reason="need a recipe",
        wait_seconds=2.0,
        sleep=web.waits.append,
    )


def look_up(web, run_dir, query="bread", **changes):
    return search(
        query,
        run_dir,
        client=web.client,
        reason="need pages",
        wait_seconds=2.0,
        sleep=web.waits.append,
        **changes,
    )


def read_page(page, run_dir):
    return read(
        page, run_dir, trust_tier=5, source_type=SourceType.ARTICLE, reason="need the text"
    )


def events(run_dir):
    return [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines()]
```

- `get_page`, `look_up` and `read_page` use your three tools with the usual settings. A test then only mentions what's special about it.
- `sleep=web.waits.append` is the trick from the start of this part.
- `**changes` in `look_up` lets a test add a setting, such as `max_results=3`.
- `events` reads the diary, as in [walkthrough 07](../07-llm-tests/0-overview.md).

### Group 1: manners

**What this group is about.** Two small habits: say your name, and don't rush. They sit in `web.py`, so `search` and `fetch` both get them.

**When they pass:** at stage A.

#### Promise 1: we say who we are

**The story.** The visitor is given a name badge, and must wear exactly that one.

```python
def test_real_client_says_who_we_are():
    client = make_client("MindMapper/0.0 (contact page)")
    assert client.headers["User-Agent"] == "MindMapper/0.0 (contact page)"
```

**Slowly.** Make the real client with a name. Then look at the notes it will send with each request. Nothing is sent here. We only look at the badge.

**If your code gets it wrong.** Forget the header, and the library uses its own name: `assert 'python-httpx/0.29.0' == 'MindMapper/0...contact page)'`.

#### Promise 2: wait first, then ask

**The story.** The pause must come *before* the knock. That way there is always a gap since the last visit, even if you've just started the program again.

```python
def test_waits_before_asking():
    order = []

    def answer(request):
        order.append("ask")
        return httpx.Response(200)

    client = httpx.Client(transport=httpx.MockTransport(answer))
    polite_get(client, BREAD_URL, wait_seconds=2.0, sleep=lambda seconds: order.append(seconds))
    assert order == [2.0, "ask"]
```

**Slowly.**

1. `order` is one list for both kinds of event.
2. The pretend neighbour writes `"ask"` in it when a request arrives.
3. `lambda seconds: order.append(seconds)` is a tiny function without a name. It writes down the number of seconds.
4. The list must be `[2.0, "ask"]`: first the wait, then the request.

**If your code gets it wrong.** The two are the other way round: `assert ['ask', 2.0] == [2.0, 'ask']`.

### Group 2: fetching and saving

**What this group is about.** One ordinary visit where all goes well. Is the photo exact? Is it labelled? Did we wait? Is it in the diary?

**Why they belong together.** They all look at the same successful visit, each from a different side.

**When they pass:** at stage B. The exception is promise 5. It expects the sign to be read, so it passes at stage C.

#### Promise 3: the photo is exact

**The story.** The page is old and has an unusual letter. Don't correct it. Photograph it.

```python
def test_page_is_saved_exactly_as_it_arrived(tmp_path):
    odd_bytes = b"<p>caf\xe9</p>\r\n"
    web = PretendWeb({"/bread": httpx.Response(200, content=odd_bytes)})
    page = get_page(web, tmp_path)
    assert (tmp_path / page.raw_file).read_bytes() == odd_bytes
```

**Slowly.**

1. The `b` before the quotes means bytes, not text. `\xe9` is one byte, an "é" in an older encoding. `\r\n` is an older way to end a line.
2. The page is fetched, and the saved file is read back as bytes.
3. They must be the same, byte for byte.

**If your code gets it wrong.** Save `reply.text`, and the é is lost for good: `assert b'<p>caf\xef\xbf\xbd</p>\r\n' == b'<p>caf\xe9</p>\r\n'`. Those three new bytes are the "I couldn't read this" sign, `�`.

#### Promise 4: the label has the address and the time

**The story.** On the back of the photo: whose house, and when.

```python
def test_page_is_labelled_with_address_and_time(tmp_path):
    page = get_page(PretendWeb(), tmp_path)
    assert page.url == BREAD_URL
    assert page.fetched_at.utcoffset().total_seconds() == 0
```

**Slowly.** `utcoffset()` answers "how far is this clock from the world clock, UTC?" The answer must be 0 seconds.

**If your code gets it wrong.** With `datetime.datetime.now()` and nothing in the brackets, the time doesn't say which clock it used. Then `utcoffset()` is `None`, and you see `'NoneType' object has no attribute 'total_seconds'`. Use `datetime.datetime.now(datetime.UTC)`.

#### Promise 5: every knock is polite, also the first

**The story.** Reading the sign means walking up to the gate. That's a visit too.

```python
def test_every_request_waits_first(tmp_path):
    web = PretendWeb()
    get_page(web, tmp_path)
    assert web.paths() == ["/robots.txt", "/bread"]
    assert web.waits == [2.0, 2.0]
```

**Slowly.** One `fetch` makes two requests: the sign, then the page, in that order. So there must be two waits of 2 seconds.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Not reading the sign | `assert ['/bread'] == ['/robots.txt', '/bread']` |
| Reading the sign with a wait of 0 | `assert [0, 2.0] == [2.0, 2.0]` |

**Trap.** `RobotFileParser` has a `.read()` that goes to the internet by itself, past your client. Get the sign with `polite_get` instead, and hand its lines to `.parse(...)`.

#### Promise 6: the visit is in the diary

**The story.** One visit, one line: which house, why, and where the photo is.

```python
def test_fetch_is_traced(tmp_path):
    page = get_page(PretendWeb(), tmp_path)
    [event] = events(tmp_path)
    assert event["step"] == "fetch"
    assert event["reason"] == "need a recipe"
    assert event["inputs"]["url"] == BREAD_URL
    assert event["outputs"]["raw_file"] == page.raw_file
```

**Slowly.** `[event] = ...` insists on exactly one line. Then four facts are checked. The last one compares the diary with the label: both must name the same file.

**If your code gets it wrong.** With no line at all, there's no diary, so you get `FileNotFoundError`. With a second line, for example one for the sign, you get `too many values to unpack`.

### Group 3: never asking twice

**What this group is about.** We have photos at home. Look there first. This is the replay idea from section 02, for pages.

**When they pass:** promise 8 at stage C, and promise 7 at stage D.

#### Promise 7: a page we have isn't downloaded again

**The story.** You ask for the bread recipe twice. The visitor should go out once.

```python
def test_same_page_is_not_downloaded_twice(tmp_path):
    web = PretendWeb()
    first = get_page(web, tmp_path)
    second = get_page(web, tmp_path)
    assert second == first
    assert web.paths().count("/bread") == 1
    assert len(events(tmp_path)) == 2
```

**Slowly.**

1. The same page is fetched twice.
2. `second == first`: the two labels must be equal, *including the time*. So the second label must be the old one, read from the file.
3. `.count("/bread")` must be 1: one download.
4. The diary has two lines. Using a saved page is also something that happened.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Never looking for a saved page | `assert FetchedPage(u...) == FetchedPage(u...)`: the times differ |
| Not writing the reuse in the diary | `assert 1 == 2` |

#### Promise 8: two pages, two photos, one look at the sign

**The story.** You visit the same house for bread and for soup. You need two photos. You don't need to read the sign again.

```python
def test_two_pages_get_two_files_but_robots_is_asked_once(tmp_path):
    web = PretendWeb({"/soup": httpx.Response(200, html="<p>Soup</p>")})
    bread = get_page(web, tmp_path)
    soup = get_page(web, tmp_path, f"{SITE}/soup")
    assert bread.raw_file != soup.raw_file
    assert web.paths().count("/robots.txt") == 1
```

**Slowly.** The street gets an extra page, `/soup`. Both pages are fetched. The file names must differ, and the sign must have been asked for once.

**If your code gets it wrong.** With one fixed file name, soup lands on top of bread: `assert 'raw/page.html' != 'raw/page.html'`. If you ask for the sign each time, you see `assert 2 == 1`.

### Group 4: staying where we're welcome

**What this group is about.** Now things go wrong: a house that isn't on the list, a sign that says no, a door that stays shut.

**Why they belong together.** In nearly all of them the visitor must do the same thing: stop, write it down, and bring nothing home that isn't a real page.

```mermaid
flowchart TD
    a["An address"]:::input --> b{"On our list?"}:::work
    b -->|"no: promise 9"| stop["Error, and<br/>one diary line"]:::bad
    b -->|yes| c{"What does<br/>the sign say?"}:::work
    c -->|"closed: promise 10"| stop
    c -->|"can't read it: promise 12"| stop
    c -->|"no sign: promise 11"| d
    c -->|open| d{"What do they say<br/>at the door?"}:::work
    d -->|"not 200: promises 13, 14"| stop
    d -->|200| ok["Save the page"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**When they pass:** promises 11 and 13 at stage B, the others at stage C. Watch promise 11. It passes at B because there's no sign check yet, and a careless check at C can break it.

#### Promise 9: we never visit a house that isn't on the list

**The story.** Three addresses that aren't on the list. Two of them *look* as if they are.

```python
@pytest.mark.parametrize(
    "url",
    [
        "https://elsewhere.example/bread",
        "https://elsewhere.example/recipes.example",
        "https://recipes.example.elsewhere.example/bread",
    ],
)
def test_unlisted_site_is_never_contacted(tmp_path, url):
    web = PretendWeb()
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path, url)
    assert web.requests == []
    assert len(events(tmp_path)) == 1  # the refusal is recorded
```

**Slowly.** Only `recipes.example` is on the list:

| Address | The house it really goes to | The trick |
|---|---|---|
| `https://elsewhere.example/bread` | `elsewhere.example` | None |
| `https://elsewhere.example/recipes.example` | `elsewhere.example` | Our name appears as a *page* |
| `https://recipes.example.elsewhere.example/bread` | `recipes.example.elsewhere.example` | Our name comes *first* |

For each one there must be an error, **no request at all**, not even for the sign, and one diary line.

**If your code gets it wrong.**

| Mistake | What happens |
|---|---|
| `"recipes.example" in url` | Addresses 2 and 3 get through |
| `hostname.startswith("recipes.example")` | Address 3 gets through |
| Refusing without a diary line | `FileNotFoundError`: there's no diary |

#### Promise 10: a closed page stays closed

**The story.** There *is* a diary in `/private/`, and the door isn't locked. The sign says no, so we don't look.

```python
def test_page_closed_by_robots_is_not_fetched(tmp_path):
    web = PretendWeb({"/private/diary": httpx.Response(200, html=BREAD_HTML)})
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path, f"{SITE}/private/diary")
    assert web.paths() == ["/robots.txt"]
    assert len(events(tmp_path)) == 1
```

**Slowly.** The page really exists on the street, so only your code's good manners can stop the visit. The notes must show one request, the sign, and nothing after it.

**If your code gets it wrong.** Skip the sign, and you see `DID NOT RAISE RuntimeError`.

#### Promise 11: no sign means come in

**The story.** Many people have no sign on the gate. That isn't a "no".

```python
def test_no_robots_file_means_no_rules(tmp_path):
    web = PretendWeb({"/robots.txt": httpx.Response(404)})
    assert get_page(web, tmp_path).url == BREAD_URL
```

**Slowly.** The sign is replaced by a 404. The fetch must simply work.

**If your code gets it wrong.** Treat every answer except 200 as "stay away", and your own error appears here, for example `RuntimeError: robots.txt does not allow https://recipes.example/bread`.

#### Promise 12: a sign we can't read means stay away

**The story.** There may be a sign, but it's hidden in fog. It might say "no". So we don't guess.

```python
@pytest.mark.parametrize("status", [429, 500, 503])
def test_unreadable_robots_means_stay_away(tmp_path, status):
    web = PretendWeb({"/robots.txt": httpx.Response(status)})
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path)
    assert web.paths() == ["/robots.txt"]
```

**Slowly.** The test runs three times: 429 ("slow down"), 500 and 503 ("something's broken"). Each time there must be an error and only one request.

**If your code gets it wrong.** `DID NOT RAISE RuntimeError`. If only the `[429]` run fails, your code treats everything from 400 to 499 as "no sign". 429 is in that family, but it means something else.

#### Promise 13: only a real page counts

**The story.** The neighbour hands you a note that says "Sorry!" That isn't a recipe. Don't file it under "bread".

```python
@pytest.mark.parametrize("status", [301, 404, 429, 500])
def test_bad_reply_is_an_error_and_is_not_saved(tmp_path, status):
    web = PretendWeb({"/bread": httpx.Response(status, html="<p>Sorry</p>")})
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path)
    assert list(tmp_path.rglob("*.html")) == []
    assert events(tmp_path)[0]["outputs"]["status"] == status
```

**Slowly.**

1. Four runs: moved, not found, too often, broken. Each sends a small HTML page along, as real sites often do.
2. There must be a `RuntimeError`.
3. `rglob("*.html")` looks for saved pages anywhere in the run folder. There must be none.
4. The diary line must include the status, so that later you can see *why* there's no page.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Never checking the status | `DID NOT RAISE`, in all four runs |
| Checking only for 400 and above | `DID NOT RAISE`, in the `[301]` run |
| Using only `reply.raise_for_status()` | `httpx.HTTPStatusError`. That's the library's own kind of error, not a `RuntimeError`, and the diary has no line yet |

#### Promise 14: we don't follow a note to another house

**The story.** The neighbour says, "The bread recipe is at number 40 now." Number 40 isn't on your list.

```python
def test_moved_page_is_not_followed_to_another_site(tmp_path):
    moved = httpx.Response(301, headers={"Location": "https://elsewhere.example/loaf"})
    web = PretendWeb({"/bread": moved, "/loaf": httpx.Response(200, html=BREAD_HTML)})
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path)
    assert web.paths() == ["/robots.txt", "/bread"]
```

**Slowly.** `/bread` answers 301, with a new address at `elsewhere.example`. That page exists on the pretend street, so following the note *would* work. The notes must show that we didn't.

**If your code gets it wrong.** With `follow_redirects=True`, `httpx` walks there by itself and brings back a page with status 200. Unless your code checks, it never learns that the page came from another house. You see `DID NOT RAISE RuntimeError`.

### Group 5: reading

**What this group is about.** We're back home, with a photo on the table. Can we copy out the recipe, keep its label, and admit it when the photo is blank?

**When they pass:** at stage E. Each test uses `fetch` first, so `fetch` must work.

#### Promise 15: keep the recipe, drop the rest

**The story.** Copy out the recipe. Leave out the menu, the adverts and the page's codes.

```python
def test_read_keeps_the_article_and_drops_the_rest(tmp_path):
    clean = read_page(get_page(PretendWeb(), tmp_path), tmp_path)
    assert "The yeast makes the dough rise." in clean.text
    assert "Shop" not in clean.text
    assert "aprons" not in clean.text
    assert "<p>" not in clean.text
```

**Slowly.** One sentence from the recipe must be there. "Shop" (from the menu), "aprons" (from the footer) and `<p>` (a tag) must not.

**If your code gets it wrong.** Return the page without cleaning it, and you see `assert 'Shop' not in '<html><head...body></html>'`.

#### Promise 16: the text carries its label

**The story.** On the copied recipe, write whose it is and how much you trust them.

```python
def test_clean_text_carries_its_source(tmp_path):
    clean = read_page(get_page(PretendWeb(), tmp_path), tmp_path)
    assert clean.source.title == "Simple bread"
    assert clean.source.url == BREAD_URL
    assert clean.source.trust_tier == 5
    assert clean.source.source_type == SourceType.ARTICLE
```

**Slowly.** The title comes from the page, the address from the `FetchedPage`, and the last two from you. The test doesn't check `date`, because that's only a hint.

**If your code gets it wrong.** A wrong value gives an `assert ... == ...` for that line. Leave out a required one, and Pydantic refuses with a `ValidationError`.

#### Promise 17: the text is saved and traced

**The story.** The copied recipe goes in the drawer too, and both jobs are in the diary.

```python
def test_clean_text_is_saved_and_traced(tmp_path):
    clean = read_page(get_page(PretendWeb(), tmp_path), tmp_path)
    assert (tmp_path / clean.clean_file).read_text(encoding="utf-8") == clean.text
    assert [event["step"] for event in events(tmp_path)] == ["fetch", "read"]
```

**Slowly.** The saved file must contain exactly the returned text. Section 05 will check excerpts against it, so the two mustn't differ. The diary must show `fetch`, then `read`.

**If your code gets it wrong.** Forget the diary line, and you see `assert ['fetch'] == ['fetch', 'read']`.

**Trap.** Write `encoding="utf-8"` when you save text. Without it, Python may choose another table on another computer.

#### Promise 18: a page without a title still gets a label

**The story.** This recipe has no name. Write the address there, so the label isn't empty.

```python
def test_page_without_a_title_uses_its_address(tmp_path):
    untitled = BREAD_HTML.replace("<title>Simple bread</title>", "").replace(
        "<h1>Simple bread</h1>", ""
    )
    web = PretendWeb({"/bread": httpx.Response(200, html=untitled)})
    assert read_page(get_page(web, tmp_path), tmp_path).source.title == BREAD_URL
```

**Slowly.** `.replace(..., "")` removes the title and the heading from the page. `Source` insists on a title, so the address takes its place.

**If your code gets it wrong.** `ValidationError: 1 validation error for Source`. That's lecture 01 at work: the form refuses to be half filled in.

#### Promise 19: a blank photo is an error

**The story.** The photo is blank. Say so. Don't hand over an empty sheet as "the recipe".

```python
def test_page_with_no_text_is_an_error(tmp_path):
    web = PretendWeb({"/bread": httpx.Response(200, html="<html><body></body></html>")})
    page = get_page(web, tmp_path)
    with pytest.raises(RuntimeError):
        read_page(page, tmp_path)
    assert events(tmp_path)[-1]["step"] == "read"  # the failure is recorded
```

**Slowly.** The fetch works, because the site did answer 200. Reading must raise an error, and the last diary line must be from `read`. `[-1]` means "the last one".

**If your code gets it wrong.** `trafilatura` returns `None`. Without a check, the trouble comes a little later: `TypeError: data must be str, not NoneType`. That's an error too, but it doesn't tell you what really happened.

#### Promise 27: leave out the list of footnotes

**The story.** Below the recipe is a long list of the books it was taken from. You're copying the recipe, not the library.

```python
def test_reference_list_is_left_out_but_footnote_marks_stay(tmp_path):
    with_references = BREAD_HTML.replace("dough rise.", "dough rise.<sup>[1]</sup>").replace(
        "</article>",
        '<ol class="mw-references references"><li>Brook, Ana. The Bread Book.</li></ol>'
        "<p>See also: rolls and buns, which are made in the same way.</p></article>",
    )
    web = PretendWeb({"/bread": httpx.Response(200, html=with_references)})
    text = read_page(get_page(web, tmp_path), tmp_path).text
    assert "The Bread Book" not in text
    assert "dough rise.[1]" in text
    assert "rolls and buns" in text
```

**Slowly.** The page gets a footnote mark in the text, a list of footnotes marked the way Wikipedia does it, and one more sentence *after* that list. The list must be gone. The mark must stay, and so must the sentence: cutting away too much would be worse than keeping the list. It's number 27 because it came later, after the first real page.

**If your code gets it wrong.** `assert 'The Bread Book' not in ...` fails, and you see the text with the list still in it.

### Group 6: searching

**What this group is about.** Asking the well-informed neighbour. Do we ask clearly? Do we understand the answer? And do we notice the difference between "nobody has that" and "I couldn't ask"?

**When they pass:** at stage F.

#### Promise 20: a tidy list

**The story.** The neighbour's note is full of scribbles. You write down a clean list.

```python
def test_search_returns_titles_addresses_and_plain_snippets(tmp_path):
    first, second = look_up(PretendWeb(), tmp_path)
    assert first.title == "Sourdough bread"
    assert first.url == "https://en.wikipedia.org/wiki/Sourdough_bread"
    assert first.snippet == "A bread & more"
    assert second.title == "Bread"
```

**Slowly.**

1. `first, second = ...` opens a list that must hold exactly two things.
2. The address is made from the title, with `_` for the space.
3. The snippet `A <span class="searchmatch">bread</span> &amp; more` must become `A bread & more`.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Leaving the tags in | `assert 'A <span clas...n> &amp; more' == 'A bread & more'` |
| Forgetting `html.unescape` | `assert 'A bread &amp; more' == 'A bread & more'` |
| Not turning spaces into `_` | An address that ends in `dough%20bread` |

#### Promise 21: we ask for what we want

**The story.** You ask for "bread & butter". The neighbour must hear all of it.

```python
def test_search_asks_politely_for_what_we_want(tmp_path):
    web = PretendWeb()
    look_up(web, tmp_path, "bread & butter", max_results=3)
    [request] = web.requests
    assert request.url.params["srsearch"] == "bread & butter"
    assert request.url.params["srlimit"] == "3"
    assert web.waits == [2.0]
```

**Slowly.** This test looks at the *request*, not the answer. `[request] = web.requests` insists on one. `request.url.params` shows the details that were sent. `"3"` is text, because everything in an address is text. And we waited once.

**If your code gets it wrong.** Glue the words into the address yourself, and the `&` cuts them off: `assert 'bread ' == 'bread & butter'`. Ignore `max_results`, and you see `KeyError: 'srlimit'`.

#### Promise 22: awkward titles still give a good address

**The story.** A page is called "Who's hungry?" In an address, `?` means "details follow", so it must be written as `%3F`.

```python
def test_special_characters_in_titles_are_escaped(tmp_path):
    reply = {"query": {"search": [{"title": "Who's hungry?", "snippet": ""}]}}
    [result] = look_up(PretendWeb({"/w/api.php": httpx.Response(200, json=reply)}), tmp_path)
    assert result.url.endswith("hungry%3F")
```

**Slowly.** The reply is replaced by one with an awkward title. `.endswith(...)` looks only at the end of the address.

**If your code gets it wrong.** `assert False`. That message says little, so print `result.url` and look. `quote` is probably missing.

#### Promise 23: the same search isn't sent twice

**The story.** You asked that this morning. Look in your notes.

```python
def test_same_search_is_replayed(tmp_path):
    web = PretendWeb()
    assert look_up(web, tmp_path) == look_up(web, tmp_path)
    assert len(web.requests) == 1
    assert [event["step"] for event in events(tmp_path)] == ["search", "search"]
    look_up(web, tmp_path, max_results=3)  # asking for a different number is a new search
    assert len(web.requests) == 2
```

**Slowly.**

1. Two equal searches must give equal lists, with one request and two diary lines.
2. Then the same words, but with `max_results=3`. That's a different question, so there must be a second request.

**If your code gets it wrong.** If the search is sent twice, you see `assert 2 == 1`. If only the words are used for the fingerprint, the last search gets the old answer, and you see `assert 1 == 2`.

#### Promise 24: "nobody has that" is an answer

**The story.** The neighbour thinks, and says "no, nobody". That's useful, and it isn't a mistake.

```python
def test_no_matches_is_an_empty_list(tmp_path):
    reply = {"query": {"search": []}}
    assert look_up(PretendWeb({"/w/api.php": httpx.Response(200, json=reply)}), tmp_path) == []
```

**Slowly.** The reply is in order, but its list is empty. You must return `[]`.

**If your code gets it wrong.** Raise an error for an empty list, and that error appears here.

#### Promise 25: "I couldn't ask" is not "nobody has that"

**The story.** The neighbour's phone is dead. If you write down "nobody has bread", your notes are wrong.

```python
@pytest.mark.parametrize(
    "reply",
    [
        httpx.Response(429),
        httpx.Response(200, json={"error": {"code": "ratelimited", "info": "Slow down"}}),
    ],
)
def test_search_error_is_not_mistaken_for_no_matches(tmp_path, reply):
    web = PretendWeb({"/w/api.php": reply})
    for _ in range(2):  # a failed search must not be saved and replayed
        with pytest.raises(RuntimeError):
            look_up(web, tmp_path)
    assert len(web.requests) == 2
    assert len(events(tmp_path)) == 2
```

**Slowly.**

1. Two runs with two kinds of trouble. The first is a 429. The second is sneaky: status 200, with an `error` inside.
2. Each search is done **twice**. `for _ in range(2)` means "do this two times". The `_` says "I don't need the number".
3. Both must raise an error, and there must be two requests. So the failure must not have been saved.
4. There are two diary lines, one for each failure.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Treating a reply with an `error` as an empty list | `DID NOT RAISE`, in the second run |
| Checking only for `error`, not the status | `JSONDecodeError`, in the first run, because this 429 has no JSON |
| Saving the reply before checking it | `KeyError: 'query'`, in the second run: the failure was replayed |

**Compare this with section 02.** There, a failed answer *was* saved, because we'd paid for it and wanted the evidence. A failed search or page costs nothing and is worth trying again. So here we keep only the diary line.

### Group 7: being interrupted

**What this group is about.** Things can stop at the worst moment: a full disk, an empty battery. What's left behind must not fool us later.

**When it passes:** at stage B, as soon as `fetch` saves the page before its label.

#### Promise 26: no label without a photo

**The story.** You're about to put the photo in the drawer, and the drawer is full. If you had already filed the label, you'd believe next week that you have the photo. So the label must not be there.

```python
def test_interrupted_save_leaves_no_label(tmp_path, monkeypatch):
    def full_disk(path, data):
        raise OSError("disk full")

    web = PretendWeb()
    with monkeypatch.context() as broken:
        broken.setattr(Path, "write_bytes", full_disk)
        with pytest.raises(OSError):
            get_page(web, tmp_path)
    assert list(tmp_path.rglob("*.json")) == []  # a label would promise a page we don't have

    page = get_page(web, tmp_path)  # the disk works again
    assert (tmp_path / page.raw_file).exists()
```

**One new tool: `monkeypatch`.** It comes with pytest, and it swaps a part of Python for a while. Here we use it to break the disk on purpose:

- `full_disk` is our broken version of saving. It takes the same two inputs as the real one, and only raises an error.
- `broken.setattr(Path, "write_bytes", full_disk)` says: "from now on, `write_bytes` means `full_disk`".
- `with monkeypatch.context() as broken:` limits this to the indented lines. After them, the disk works again.

**Slowly.**

1. The disk is "full", and we fetch the page. Saving the photo fails with an `OSError`, Python's error for trouble with files.
2. `rglob("*.json")` looks for labels anywhere in the run folder. There must be none.
3. The disk works again, and we fetch the same page. Now it must succeed, and the photo must really exist.

**If your code gets it wrong.** Save the label first, and step 2 finds it: `assert [PosixPath('/...274131.json')] == []`.

**What it does *not* show.** We break only the saving of the photo. A real power cut can come at any moment, but this is the one that would leave a false label.

### All 27 promises on one page

| | Promise | The one line to look at |
|---|---|---|
| 1 | We say who we are | `client.headers["User-Agent"]` |
| 2 | Wait, then ask | `order == [2.0, "ask"]` |
| 3 | The photo is exact | `.read_bytes() == odd_bytes` |
| 4 | The label has address and time | `utcoffset()` |
| 5 | Every knock is polite | `web.waits == [2.0, 2.0]` |
| 6 | The visit is in the diary | `[event] = events(tmp_path)` |
| 7 | A page isn't downloaded twice | `second == first` |
| 8 | Two photos, one look at the sign | `.count("/robots.txt") == 1` |
| 9 | Only houses on the list | `web.requests == []` |
| 10 | Closed stays closed | `web.paths() == ["/robots.txt"]` |
| 11 | No sign means come in | `.url == BREAD_URL` |
| 12 | An unreadable sign means stay away | `web.paths() == ["/robots.txt"]` |
| 13 | Only a real page counts | `rglob("*.html")` |
| 14 | No following to another house | `web.paths() == ["/robots.txt", "/bread"]` |
| 15 | Recipe in, adverts out | `"aprons" not in clean.text` |
| 16 | The text has its label | `clean.source...` |
| 17 | The text is saved | `.read_text(...) == clean.text` |
| 18 | No title? Use the address | `.source.title == BREAD_URL` |
| 19 | A blank photo is an error | `events(tmp_path)[-1]["step"]` |
| 20 | A tidy list | `first.snippet == "A bread & more"` |
| 21 | We ask for what we want | `params["srsearch"]` |
| 22 | Awkward titles work | `.endswith("hungry%3F")` |
| 23 | The same search is replayed | `len(web.requests) == 1` |
| 24 | Nothing found is an answer | `== []` |
| 25 | A failure isn't "nothing found" | `len(web.requests) == 2` |
| 26 | No label without a photo | `rglob("*.json")` |
| 27 | Footnotes out, their marks stay | `"The Bread Book" not in text` |

Promises 9 and 12 run three times each, 13 runs four times and 25 runs twice. That makes 35 tests.

### What these tests do *not* check

- **That the real Wikipedia answers as we think.** I copied the shape of its reply from its documentation. Your first real visit is the check.
- **That the cleaning works on real pages.** Our page is tiny and tidy.
- **That every request goes through `polite_get`.** A forgotten `client.get` usually shows up as a missing wait. A download by another library wouldn't be noticed here.
- **What happens when the connection fails.** `httpx` raises its own error then.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest tests/test_web.py -q
```

To run only some tests, choose them by a word in their names:

```bash
.venv/bin/python -m pytest tests/test_web.py -q -k "robots"
```

To run just one:

```bash
.venv/bin/python -m pytest tests/test_web.py::test_waits_before_asking -q
```

Predict first (optional):
1. How many of the 35 pass today?
2. How many passed before `web.py` was written?
3. How long do all those 2-second waits take?

Answers: (1) All of them. (2) None. (3) No time. The waits are only written down.

**The surprise from section 02 is here too.** Python counts `NotImplementedError` as a kind of `RuntimeError`. So an empty `fetch` satisfies `pytest.raises(RuntimeError)`. Those tests still failed when `fetch` was empty, because each one also checks something else, such as the diary or the list of requests.

If you run the whole suite, all tests of sections 01 to 03 pass: 57 for sections 01 and 02, and these 35. The tests of later sections fail until their code is written.

## 4. Experiment (optional, once your code passes)

Put each change back afterwards.

1. In `ROBOTS`, change `/private/` to `/`. Which visits still work?
2. In `get_page`, change `wait_seconds` to 5.0. Which test complains?
3. In `BREAD_HTML`, remove the `<article>` and `</article>` tags. Does `read` still find the recipe?

Answers: (1) Only those where a test replaces the sign. `/` is the start of every path, so everything is closed. (2) Only promise 5, which expects waits of 2.0. (3) Yes, all the tests still pass. The library also uses other clues, such as `<main>` and the paragraphs.

## 5. Explain-back checklist

- [ ] I can say how the tests avoid the internet.
- [ ] I can say how a test checks waiting without waiting.
- [ ] I can say why the pretend street answers for every house.
- [ ] I can explain the two addresses that only look allowed.
- [ ] I can say why a missing sign and an unreadable sign give opposite results.
- [ ] I can say why a failed search isn't saved, while a failed model answer is.
- [ ] I can name one thing these tests do not prove.

Docs: [httpx mock transports](https://www.python-httpx.org/advanced/transports/) · [robots.txt standard](https://www.rfc-editor.org/rfc/rfc9309.html) · [robotparser](https://docs.python.org/3/library/urllib.robotparser.html) · [trafilatura](https://trafilatura.readthedocs.io/en/latest/usage-python.html) · [parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html)
