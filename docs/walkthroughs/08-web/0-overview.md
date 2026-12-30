# Walkthrough 08: the web manners (`web.py`)

*Before this: [Lecture 03, Getting pages from the web](../../lectures/03-getting-pages/0-overview.md) · After this: [Walkthrough 09, fetching a page](../09-fetch/0-overview.md) · [Reading guide](../../README.md)*

Covers `src/MindMap/tools/web.py`. Read lecture 03 first, at least sections 5.1 to 5.4. Its tests are group 1 in [walkthrough 12](../12-web-tests/0-overview.md).

In the flowcharts, blue is data, purple is work being done, green is a good result and red is an error.

## 1. Purpose and big picture

### The whole idea in one minute

In lecture 03, a visitor goes from house to house collecting recipes. Before the first visit, they need two habits:

1. **Wear a name badge,** so people know who is at the door.
2. **Pause before every knock,** so nobody is disturbed too often.

This file is those two habits, and nothing more. It doesn't know which house to visit or what to do with the recipe. That's for `search` and `fetch`.

```mermaid
flowchart TD
    make["<b>make_client</b><br/>put on the name badge<br/>once per run"]:::work --> client["The client<br/>(the visitor)"]:::input
    client --> search["search"]:::work
    client --> fetch["fetch"]:::work
    search --> polite["<b>polite_get</b><br/>pause, then knock"]:::work
    fetch --> polite
    polite --> reply["The reply"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| In the story | In the code |
|---|---|
| The visitor | `client` |
| The name badge | The `User-Agent` header |
| Giving up when nobody answers | `timeout=20.0` |
| The pause | `sleep(wait_seconds)` |
| The knock | `client.get(...)` |
| What they say at the door | The returned `httpx.Response` |

| | What goes in | What comes out |
|---|---|---|
| `make_client` | A name | A client that uses this name every time |
| `polite_get` | A client, an address and a waiting time | One reply |

## 2. Block by block

### Group 1: the top of the file

*Question: what do we need before we start?*

```python
"""Shared web manners for the search and fetch tools (section 03).

Spec: docs/lectures/03-getting-pages/0-overview.md, section 7. Tests: tests/test_web.py, group 1.
"""
import time
from collections.abc import Callable

import httpx
```

- The text in `"""` says what the file is for, and where to find its spec and tests.
- `time` comes with Python. We need its `sleep` function, which pauses the program.
- `Callable` is the label for "a function you can hand over". You met it with `send` in section 02.
- `httpx` is the library that makes requests. The empty line above it separates outside libraries from Python's own.

### Group 2: the name badge

*Question: how does every request say who we are?*

```python
def make_client(user_agent: str) -> httpx.Client:
    """Return the real web client: it says who we are and gives up after 20 seconds of silence."""
    return httpx.Client(headers={"User-Agent": user_agent}, timeout=20.0)
```

**Slowly.**

1. `user_agent: str` is the name you want on the badge.
2. `httpx.Client(...)` makes the visitor. Nothing is sent yet.
3. `headers={"User-Agent": user_agent}` puts the badge on. A client remembers its headers and adds them to every request, so you can't forget it on the tenth visit.
4. `timeout=20.0` says how long to stand at a silent door.

Try it. This sends nothing:

```python
from MindMap.tools.web import make_client

client = make_client("MindMapperBot/0.0 (https://example.org/our-page)")
print(client.headers["User-Agent"])
print(client.timeout)
print(client.follow_redirects)
```
```text
MindMapperBot/0.0 (https://example.org/our-page)
Timeout(timeout=20.0)
False
```

The last line is something we *didn't* set. By default, `httpx` doesn't follow a "we moved" note to another house. That's what we want, so we leave it alone.

**Trap: 20 seconds of silence, not 20 seconds in all.** The clock starts again whenever something arrives. Think of a friend who tells a very long story. As long as they keep talking, you stay. You leave only after 20 seconds with no word. So a very slow page can take longer than 20 seconds.

**Why this way.** The rejected alternative is `httpx.get(url)`, which needs no client. It's shorter, but then the name has to be added at every call. The day someone forgets, we knock as `python-httpx/0.29.0`. A client can also use the same connection again for the next page on a site, which is quicker and easier on that site.

**Why 20?** It's a judgement, not a rule. The library's own default is 5 seconds, which is short for a slow site. We make few requests, so waiting a little longer does no harm.

### Group 3: pause, then knock

*Question: how do we make sure we never rush?*

**The inputs**

```python
def polite_get(
    client: httpx.Client,
    url: str,
    *,
    params: dict[str, str | int] | None = None,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
) -> httpx.Response:
    """Wait, then make one GET request. Every request the app makes to a website goes through here."""
```

| Input | Meaning | If you leave it out |
|---|---|---|
| `client` | The visitor, with the badge on | Error |
| `url` | Which door | Error |
| `params` | Extra details for the address, such as search words | No details |
| `wait_seconds` | How long to pause | Error |
| `sleep` | *How* to pause | A real pause |

- Everything after the lone `*` must be named. So a call reads clearly: `wait_seconds=5.0`, not a mysterious `5.0`.
- `wait_seconds` has no default **on purpose**. Whoever calls this must choose. Searches use 5 seconds and pages use 2 (lecture 03, section 6).
- `sleep` is swappable, like `send` in section 02. The default is `time.sleep`, with no brackets: we hand over the function, and don't run it here.

**The work**

```python
    sleep(wait_seconds)
    return client.get(url, params=params)
```

**Slowly.**

1. `sleep(wait_seconds)` pauses. Python goes no further until it's over.
2. `client.get(...)` sends one request and waits for the reply.
3. `params=params` looks odd. The left one is the name of `httpx`'s input. The right one is *our* value.
4. The reply is returned as it is.

Here is the whole thing with a pretend neighbour. Instead of pausing, our own `sleep` prints a line:

```python
import httpx
from MindMap.tools.web import polite_get

def neighbour(request):
    return httpx.Response(200, text="Hello, " + request.headers["User-Agent"])

visitor = httpx.Client(
    transport=httpx.MockTransport(neighbour),
    headers={"User-Agent": "MindMapperBot/0.0"},
)

def loud_sleep(seconds):
    print("waiting", seconds)

reply = polite_get(
    visitor,
    "https://recipes.example/bread",
    params={"size": 2},
    wait_seconds=2.0,
    sleep=loud_sleep,
)
print(reply.status_code)
print(reply.url)
print(reply.text)
```
```text
waiting 2.0
200
https://recipes.example/bread?size=2
Hello, MindMapperBot/0.0
```

The wait came first. The details were added to the address. And the neighbour read our badge.

**Why wait before, and not after?** Suppose the program crashes right after a visit, and you start it again. A pause *after* the knock would be lost in the crash. A pause *before* it always happens.

**Why always wait, even the first time?** The rejected alternative is remembering when we last visited each site, and waiting only for the time that's left. That's faster, but the code must then keep a list of sites and times. Ours remembers nothing, so there's less to go wrong. The price is a few seconds per run.

**Trap: a 404 comes back as a normal reply.** `polite_get` doesn't judge:

```python
def nobody_home(request):
    return httpx.Response(404)

visitor2 = httpx.Client(transport=httpx.MockTransport(nobody_home))
print(polite_get(visitor2, "https://recipes.example/cake", wait_seconds=0).status_code)
```
```text
404
```

That's on purpose. For a recipe, 404 is a failure. For the sign on the gate, 404 means "no sign, come in". Only the caller knows which one it is, so the caller checks.

### What this file does *not* do

- **It doesn't check your list of sites or `robots.txt`.** `fetch` does that (see [walkthrough 09](../09-fetch/0-overview.md)).
- **It doesn't write in the diary.** `search` and `fetch` do, because they know *why* we're visiting.
- **It doesn't try again.** One call is one knock.
- **It doesn't force anyone to use it.** Someone could still write `client.get(...)` in another file and skip the pause. Most tests would notice the missing wait.
- **It doesn't check the name.** You could pass in an empty one. Use the format from lecture 03, section 6.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest tests/test_web.py -q
```

Predict first (optional):
1. When only `web.py` was written, how many of the 34 tests passed?
2. Did the other failures mean that `web.py` was wrong?
3. In the example with `loud_sleep`, how long did the program really wait?

Answers: (1) Two, the tests in group 1. (2) No. They were waiting for `fetch`, `read` and `search`. With `fetch` written too, 22 pass. (3) No time at all. `loud_sleep` only prints.

## 4. Experiment (optional)

Put each change back afterwards. To run only the two tests for this file:

```bash
.venv/bin/python -m pytest tests/test_web.py -q -k "who_we_are or waits_before"
```

1. Swap the two lines in `polite_get`, so that the request comes first. (You'll need to keep the reply in a variable.)
2. Change `sleep(wait_seconds)` to `time.sleep(wait_seconds)`. What happens, and how long does it take?
3. Remove `timeout=20.0`. Do the tests notice?

Answers:
1. One test fails: `assert ['ask', 2.0] == [2.0, 'ask']`.
2. One test fails, after a real pause of 2 seconds: `assert ['ask'] == [2.0, 'ask']`. The code ignored the `sleep` it was given.
3. No. Nothing tests the timeout. The client would quietly go back to 5 seconds. Testing this well would need a pretend site that stays silent, so for now we check it by reading.

## 5. Explain-back checklist

- [ ] I can say why the name goes on the client and not on each request.
- [ ] I can explain "20 seconds of silence".
- [ ] I can say why the pause comes before the request.
- [ ] I can say why `wait_seconds` has no default, but `sleep` does.
- [ ] I can say why `polite_get` returns a 404 without complaining.
- [ ] I can name two things this file leaves to `fetch`.

Docs: [httpx clients](https://www.python-httpx.org/advanced/clients/) · [httpx timeouts](https://www.python-httpx.org/advanced/timeouts/) · [time.sleep](https://docs.python.org/3/library/time.html#time.sleep)
