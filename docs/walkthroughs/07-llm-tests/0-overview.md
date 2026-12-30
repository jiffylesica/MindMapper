# Walkthrough 07: the section 02 tests

*Before this: [Walkthrough 06, llm.py, the helper and the line to the tutor](../06-llm/0-overview.md) · After this: [Lecture 03, Getting pages from the web](../../lectures/03-getting-pages/0-overview.md) · [Reading guide](../../README.md)*

Covers `tests/test_trace.py`, `tests/test_llm.py` and `tests/test_import_rule.py`. The code they test has its own walkthroughs: [walkthrough 05](../05-trace/0-overview.md) and [walkthrough 06](../06-llm/0-overview.md).

This was written before the code existed. The code was added on 2026-12-22 and passes every test. Where you read "your code", it now means the code in `trace.py` and `llm.py`.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a failure.

## 1. Purpose and big picture

### The whole idea in one minute

Imagine you're studying, and you have a **tutor you can text**. The tutor is good, but charges for every message: a little for reading yours, and more for writing back.

You're busy, so a **helper** does the texting for you. The helper has a few jobs: send your question, bring back the answer, keep a copy, note the cost in a diary, and stop when your budget runs out.

Would you let a brand-new helper loose on a tutor who charges real money? Better to practise first. So **a friend plays the tutor**. The friend always texts back the same thing, "A wheel.", and it costs nothing. You watch what the helper does and check: "Did they bring the answer? Did they write down the cost? Did they stop when the money ran out?"

These tests are that practice. **The helper is the code in `trace.py` and `llm.py`.** The tests were written first, so there was a clear list of things to check before the helper existed.

```mermaid
flowchart TD
    test["<b>A test</b><br/>one thing to check"]:::input --> code["<b>Your code</b><br/>the helper"]:::work
    code <-->|instead of the real tutor| fake["<b>FakeSend</b><br/>the friend playing the tutor"]:::input
    code --> files["Files in a<br/>temporary folder"]:::input
    files --> check{"Is everything<br/>as promised?"}:::work
    check -->|yes| pass["Passed"]:::good
    check -->|no| fail["Failed"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| In the story | In the code |
|---|---|
| The real tutor, who charges | A language model, reached through `anthropic_send` |
| Your helper | `call_llm` |
| Writing in the diary | `write_trace_event` |
| The friend playing the tutor | `FakeSend` |
| The question you practise with | `REQUEST`: "Name one part of a bicycle." |
| The folder of saved answers | `llm/`, inside the run's folder |
| One thing to check | One `test_...` function |
| A fresh diary and an empty folder for each practice | `tmp_path` |

(It's the same idea as the secretary and the expert in lecture 02: someone who asks a paid expert for you.)

Nothing here uses the network or costs money. All 19 tests pass. (Group 8 adds one extra test, which guards a rule.)

### The 19 checks at a glance

Each test is a **promise** your code must keep. The stages are the build order in lecture 02, section 7.

| Promise | Tests | Passes from stage |
|---|---|---|
| The diary is complete and never overwritten | 6 | A |
| You get the answer, the right cost, a saved copy and a diary line | 4 | B |
| A changed question is sent again | 1 | B |
| The same question is never paid for twice | 2 | C |
| A replay works even with no budget | 1 | C |
| No budget means no call | 2 | D |
| An unfinished answer is an error, but is kept | 3 | E |

## 2. Block by block

### First, how to read a test

Nearly every test has the same three parts: **set up, act, check**. Here is a tiny one:

```python
def add_up(prices):
    return sum(prices)

def test_total_is_correct():
    prices = [2, 3]             # set up
    total = add_up(prices)      # act
    assert total == 5           # check

test_total_is_correct()
print("no complaint, so it passed")
```
```text
no complaint, so it passed
```

`assert` means "this must be true". If it is, nothing happens. If not, Python raises an error and the test fails.

You normally don't call tests yourself. **pytest** finds every function whose name starts with `test_` and runs it.

### Four pieces of Python these files use

You'll see these again and again, so here is each one alone.

**1. `|` merges two dictionaries.** If both have the same key, the right-hand one wins:

```python
usual = {"size": "small", "sugar": 1}
print(usual | {"sugar": 0})
```
```text
{'size': 'small', 'sugar': 0}
```

The tests use it for "the usual settings, but change this one".

**2. `**` packs and unpacks named arguments.** In a `def` line it *collects* them into a dictionary. In a call it does the reverse and *spreads* a dictionary out:

```python
def order(**changes):
    return changes

print(order(sugar=0))
print(order(**{"sugar": 0}))
```
```text
{'sugar': 0}
{'sugar': 0}
```

**3. `[x] = some_list` opens a list that should hold exactly one thing.** Think of a parcel that should contain one book. Compare keeping the parcel with opening it:

```python
parcel = ["book"]

x = parcel        # no brackets: x is the whole parcel
print(x)

[x] = parcel      # brackets: x is the thing inside
print(x)
```
```text
['book']
book
```

The left side is a picture of what you expect: "a list with one space in it, and I'll call whatever is there `x`". Python matches the picture to the real list. If the number of things is different, it stops with an error:

```python
for parcel in (["book"], [], ["book", "pen"]):
    try:
        [x] = parcel
        print(parcel, "-> x is", x)
    except ValueError as error:
        print(parcel, "-> ValueError:", error)
```
```text
['book'] -> x is book
[] -> ValueError: not enough values to unpack (expected 1, got 0)
['book', 'pen'] -> ValueError: too many values to unpack (expected 1)
```

So one short line does two jobs: it **takes the item out**, and it **checks there was only one**. In a test, that error makes the test fail, which is what we want. `[event] = read_events(tmp_path)` means "there must be one diary line; give it to me".

The usual alternative, `x = parcel[0]`, takes the first item and says nothing if there are more. A diary line written twice by mistake would go unnoticed. The technical name for the bracket version is **unpacking**.

**4. A lone `*` in a `def` line means "name everything after this".**

```python
def pay(amount, *, tip):
    return amount + tip

print(pay(10, tip=2))

try:
    pay(10, 2)
except TypeError as error:
    print("TypeError:", error)
```
```text
12
TypeError: pay() takes 1 positional argument but 2 were given
```

That stops you from mixing up two numbers by putting them in the wrong order.

### Group 1: the shape of the code being tested (`llm.py`)

*Question: what goes in, and what comes out?* The insides are explained in [walkthrough 06](../06-llm/0-overview.md).

**Three imports used in the inputs**

```python
from collections.abc import Callable
from pathlib import Path
from typing import Any
```

- `Callable` is the type of "something you can call", such as a function. It gets its own explanation just below.
- `Path` is a file or folder location.
- `Any` means "any type is fine here".
- **Why this way.** These are labels for the reader. The rejected alternative is leaving them out. The code would still run, but you'd have to guess what each input should be.

**`Callable`, slowly**

*Step 1: a function is a thing you can hand over.* Writing `shout("hi")` *runs* the function. Writing `shout`, with no brackets, means the function *itself*, like handing someone a tool without using it.

```python
def shout(text):
    return text.upper() + "!"

def whisper(text):
    return text.lower() + "..."

def greet(name, speak):
    return speak("Hello " + name)

print(greet("Sam", shout))
print(greet("Sam", whisper))
```
```text
HELLO SAM!
hello sam...
```

`greet` doesn't know how to speak. It uses whichever function it was given. Inside `greet`, `speak` is just a name for that function.

*Step 2: label that input.* A label such as `name: str` tells the reader what to pass in. What is the label for "a function"? That's `Callable`:

```python
from collections.abc import Callable

def greet(name: str, speak: Callable[[str], str]) -> str:
    return speak("Hello " + name)

print(greet("Sam", str.upper))
```
```text
HELLO SAM
```

Read `Callable[[str], str]` in two halves:

| Part | Meaning |
|---|---|
| `[str]`, the inner brackets | What goes **in**: one piece of text |
| `str`, after the comma | What comes **out**: a piece of text |

More examples: `Callable[[int, int], int]` takes two whole numbers and returns one. `Callable[[], str]` takes nothing and returns text.

*Step 3: what the import line does.* `from collections.abc import Callable` fetches that label from Python's own toolbox. `collections.abc` comes with Python, so there is nothing to install.

*Step 4: how we use it here.* `call_llm` has an input called `send`. It is the function that posts the request, and we can swap it:

```mermaid
flowchart TD
    real["<b>anthropic_send</b><br/>the real one"]:::input -->|real run| send["<b>send</b><br/>any function that takes a dict<br/>and returns a dict"]:::work
    fake["<b>FakeSend()</b><br/>the pretend one"]:::input -->|tests| send
    send --> wrapper["<b>call_llm</b><br/>runs send(request)"]:::work
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
```

- **Trap.** Pass `send=anthropic_send`, not `send=anthropic_send(request)`. The second runs it at once and hands over its *result*.
- **What it does *not* do.** `Callable` is only a label. Python doesn't check it when the program runs. If you pass in the wrong thing, you get an error later, when the code tries to call it.

**`LLMResponse`: what you get back**

```python
class LLMResponse(BaseModel):
    """What the rest of the app gets back from a model call."""

    text: str
    input_tokens: int
    output_tokens: int
    stop_reason: str
    cost_usd: float
    replayed: bool
```

- **What it does.** A Pydantic form with six required boxes. It holds the few facts the rest of the app needs. The full reply stays on disk.
- `replayed` says whether the answer came from the saved answers (`True`) or a new call (`False`).
- **Why this way.** The rejected alternative is handing the whole app the reply object made by Anthropic's library. The next part explains why we don't.
- **Trap.** It inherits from plain `BaseModel`, not our `StrictModel`. Unknown fields are therefore ignored, not refused.

**Whose library, and why keep it in one file?**

The company is **Anthropic**, which makes the Claude models. An **SDK** (software development kit) is not a person or a company. It's a library a company publishes so that your code can use its service easily. Anthropic's Python SDK is the package called `anthropic`.

Think of travelling with one plug adapter. The wall socket differs by country, but your devices only ever meet the adapter. In a new country you change the adapter, not every device. Here the socket is Anthropic's library, the adapter is `llm.py`, and the devices are the stages of the app.

```mermaid
flowchart TD
    sdk["<b>anthropic</b><br/>Anthropic's library"]:::input --> llm["<b>llm.py</b><br/>the adapter"]:::work
    llm -->|LLMResponse| a["Extract"]:::good
    llm -->|LLMResponse| b["Any other stage<br/>that uses a model"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
```

The difference shows when a stage wants the answer's text:

| | Every stage gets Anthropic's object | Every stage gets our `LLMResponse` |
|---|---|---|
| To get the text | Search `reply.content` for the text block | `answer.text` |
| Anthropic changes its reply, or you switch company | Fix every stage | Fix `llm.py` |
| To test a stage | Imitate Anthropic's object | Fill in six simple boxes |
| Cost and `replayed` | Not in the reply; work them out each time | Already there |

- **What it does *not* do.** It doesn't make switching company free. The request is still written in Anthropic's format, so that would need changing too.

**`call_llm`: the main function**

```python
def call_llm(
    run_dir: Path,
    request: dict[str, Any],
    *,
    send: Callable[[dict[str, Any]], dict[str, Any]],
    step: str,
    reason: str,
    input_usd_per_mtok: float,
    output_usd_per_mtok: float,
    max_usd: float,
    spent_usd: float = 0.0,
) -> LLMResponse:
    """Answer `request` from the saved copy, or call `send`, save the exchange and trace it.

    Refuses to call `send` when the budget is used up.
    """
```

It looks long, but the inputs fall into five small groups:

| Inputs | What they are for |
|---|---|
| `run_dir`, `request` | Where to save, and what to ask |
| `send` | Who gets the question: the real tutor or the friend |
| `step`, `reason` | What to write in the diary |
| `input_usd_per_mtok`, `output_usd_per_mtok` | The two prices |
| `max_usd`, `spent_usd` | The limit, and what is already spent |

- The lone `*` means everything after it must be named. Two prices side by side would be easy to swap by accident.
- `Callable[[dict[str, Any]], dict[str, Any]]` reads as "a function that takes one dictionary and returns a dictionary". The inner square brackets hold the inputs.
- `-> LLMResponse` says what comes back.
- **Why this way.** `send` is passed in, so a test can hand over a pretend one. The rejected alternative is creating the real client inside, which would make every test need the network.

**`anthropic_send`: the line to the real tutor**

```python
def anthropic_send(request: dict[str, Any]) -> dict[str, Any]:
    """Send one request to the Claude API and return the response as a plain dict."""
```

- It matches the shape that `send` asks for: one dictionary in, one dictionary out.
- It's the only function that will touch the network. No test calls it, so passing all 19 tests does **not** prove that this one works. [Walkthrough 06](../06-llm/0-overview.md) lists what was checked another way, and what still needs a real call.

### Before the tests: the map of the groups

There are 16 promises. That's too many to hold in your head at once, so they're sorted into groups, and each group asks **one question**:

```mermaid
flowchart TD
    g2["<b>Group 2</b><br/>Can I trust the diary?<br/>promises 1 to 6"]:::work --> g4["<b>Group 4</b><br/>Does one normal call work?<br/>promises 7 to 10"]:::work
    g3["<b>Group 3</b><br/>The pretend equipment<br/>no promises"]:::input --> g4
    g4 --> g5["<b>Group 5</b><br/>Do we ever pay twice?<br/>promises 11 to 13"]:::work
    g5 --> g6["<b>Group 6</b><br/>Does the limit hold?<br/>promises 14 and 15"]:::work
    g6 --> g7["<b>Group 7</b><br/>What if the answer<br/>is unfinished?<br/>promise 16"]:::work
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
```

Read it downwards: each group relies on the one above. The diary comes first because every later group reads it. A normal call comes before replays, because you can't replay something that never worked.

**How each promise is explained.** You'll see the same four parts every time:

1. **The story:** what is promised, using the tutor and the helper.
2. **The code:** exactly as it is in the file.
3. **Slowly:** what happens, step by step, with real values.
4. **If your code gets it wrong:** the likely mistakes, and what pytest shows you. I made each of these mistakes on purpose in a scratch copy, so these are real messages. Long ones are shortened.

**How to read a failure message.** Most look like this:

```text
assert 2 == 1
```

It shows the two values that should have been equal. In these tests **the left one is what your code produced, and the right one is what was promised**. So this says "I got 2, but you promised 1".

### Group 2: can I trust the diary? (`test_trace.py`)

**What this group is about.** Your helper keeps a diary. Every time they do something, they add one line. A month later you wonder "why did we ask that, and what did it cost?", and the diary tells you. In the code, the diary is `trace.jsonl` and the function that writes in it is `write_trace_event`.

A diary is only useful if you can trust it. These six tests ask what could make you stop trusting it:

| A diary you can't trust... | The promise that prevents it |
|---|---|
| has details missing | 1. Every line is complete |
| has unclear times | 2. Times are in UTC |
| has old pages torn out | 3. Old lines are never touched |
| can't be started in a new place | 4. The folder is made if needed |
| has entries that run into each other | 5. One event stays on one line |
| has half-written entries | 6. A bad entry leaves no mess |

There is no tutor in this group at all, only the diary. These tests only write to a file and read it back.

**When they pass:** all six at stage A, once `write_trace_event` is written.

#### The imports

```python
"""Acceptance tests for section 02: the append-only trace."""
import json
from datetime import UTC, datetime

import pytest

from MindMap.trace import write_trace_event
```

- `json` turns each diary line back into a dictionary, so the test can look inside.
- `UTC` and `datetime` are for promise 2, which checks times.
- `pytest` is needed for promise 6, which checks that an error happens.
- The last line fetches the function being tested.

#### Two helpers, so the tests stay short

```python
def write(run_dir, **changes):
    event = {
        "step": "bake",
        "decided_by": "code",
        "decision": "set oven to 180",
        "reason": "recipe says so",
        "inputs": {"recipe": "bread"},
        "outputs": {"ok": True},
    } | changes
    write_trace_event(run_dir, **event)


def read_events(run_dir):
    return [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines()]
```

These aren't tests. Their names don't start with `test_`, so pytest doesn't run them by itself. They save us repeating the same lines six times.

**`write` puts one ordinary event in the diary.** The event is about baking: "set oven to 180, because the recipe says so". It has nothing to do with tutors, and that's fine: a diary can record anything. A test can change any part of it:

| The test writes | What goes in the diary |
|---|---|
| `write(folder)` | The usual baking event |
| `write(folder, step="first")` | The same event, but `step` is `"first"` |

Follow `write(folder, step="first")` through the three pieces of Python from earlier:

1. `**changes` collects the extra input into `{"step": "first"}`.
2. `| changes` lays that over the usual event. `"bake"` is replaced by `"first"`, and the rest stays.
3. `**event` spreads the result out into named arguments for `write_trace_event`.

**`read_events` reads the diary back.** Read the long line in this order:

1. `run_dir / "trace.jsonl"` is the file's location. This `/` isn't division. With a `Path`, it joins a folder and a name.
2. `.read_text()` gives the whole file as one long piece of text.
3. `.splitlines()` cuts it into a list, one item per line.
4. `json.loads(line)` turns one line into a dictionary, and `for line in ...` repeats that for every line.

So you get a list of dictionaries, one for each event.

#### Promise 1: every line is complete

**The story.** Write one thing in the diary, then open it. There should be exactly one line, with every detail filled in.

```python
def test_one_event_is_one_json_line_with_every_field(tmp_path):
    write(tmp_path)
    [event] = read_events(tmp_path)
    assert set(event) == {
        "timestamp", "step", "decided_by", "decision", "reason", "inputs", "outputs", "cost_usd",
    }
    assert event["inputs"] == {"recipe": "bread"}
    assert event["cost_usd"] == 0.0
```

**Slowly.**

1. `tmp_path` is a new, empty folder. pytest makes one for each test and hands it over because the test names it as an input. No test can see another test's files.
2. `write(tmp_path)` adds the usual baking event. The file now holds a line like this (it's one long line; the order of the keys doesn't matter):

    ```json
    {"timestamp": "2026-12-21T23:10:45.075770+00:00", "step": "bake", "decided_by": "code", "decision": "set oven to 180", "reason": "recipe says so", "inputs": {"recipe": "bread"}, "outputs": {"ok": true}, "cost_usd": 0.0}
    ```

3. `[event] = read_events(tmp_path)` opens the list and insists on exactly one event.
4. `set(event)` gives just the *names* of the boxes, not what's in them:

    ```python
    event = {"step": "bake", "cost_usd": 0.0}
    print(set(event) == {"cost_usd", "step"})
    print(set(event) == {"cost_usd", "step", "reason"})
    ```
    ```text
    True
    False
    ```

    Order doesn't matter in a set, but nothing may be missing or extra. The test wants exactly eight names.
5. `event["inputs"]` must have come back unchanged.
6. `cost_usd` must be `0.0`. Look back at `write`: it never mentions a cost. So this checks that the cost is zero when nobody gives one.

**A detail worth noticing.** `write` hands over six things, but the line has eight. The other two are `cost_usd`, which has a default, and `timestamp`, which your function must add itself.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Forgetting `timestamp` | The two sets of names don't match. Promise 2 fails too, with `KeyError: 'timestamp'` |
| Misspelling a key, such as `decidedby` | The two sets don't match |

#### Promise 2: times are in UTC

**The story.** You're in London and your tutor is in New York. You both write down "3 o'clock". Which came first? You can't tell. So everyone uses one shared clock, called **UTC**.

```python
def test_timestamp_is_utc(tmp_path):
    before = datetime.now(UTC)
    write(tmp_path)
    stamp = datetime.fromisoformat(read_events(tmp_path)[0]["timestamp"])
    assert stamp.utcoffset().total_seconds() == 0
    assert before <= stamp <= datetime.now(UTC)
```

**Slowly.** The test can't know in advance what the exact time will be. So it uses a sandwich:

```mermaid
flowchart TD
    before["Note the time<br/><b>before</b>"]:::input --> w["Write the event<br/>your code stamps it"]:::work --> after["Note the time<br/>after"]:::input
    after --> q{"Is the stamp<br/>in between, and<br/>is it UTC?"}:::work
    q -->|yes| p["Pass"]:::good
    q -->|no| f["Fail"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

1. `before = datetime.now(UTC)` notes the time.
2. `write(tmp_path)` runs your code, which adds its own time.
3. The next line is best read from the inside out. `read_events(tmp_path)` gives the list of events, `[0]` takes the first one, and `["timestamp"]` takes its time, which is text. `datetime.fromisoformat(...)` turns that text back into a real time that can be compared.
4. `stamp.utcoffset()` asks "how far is this clock from UTC?" The answer must be zero.
5. `before <= stamp <= datetime.now(UTC)` checks both sides of the sandwich in one go.

**Why check two things?** The offset check alone would accept a UTC time from last year. The sandwich proves it's the time *now*.

**If your code gets it wrong.** Writing `datetime.now()` without `UTC` gives:

```text
AttributeError: 'NoneType' object has no attribute 'total_seconds'
```

That message is unfriendly, so here is what it means. A time made without a zone doesn't know its distance from UTC, so `utcoffset()` answers `None`, meaning "no idea". The test then asks `None` for its seconds, and `None` has none.

#### Promise 3: old lines are never touched

**The story.** You write a second entry. The first must still be there, exactly as it was. Nobody rubs out yesterday to write today.

```python
def test_later_events_are_appended_not_overwritten(tmp_path):
    write(tmp_path, step="first")
    first_line = (tmp_path / "trace.jsonl").read_text()
    write(tmp_path, step="second")
    assert (tmp_path / "trace.jsonl").read_text().startswith(first_line)
    assert [e["step"] for e in read_events(tmp_path)] == ["first", "second"]
```

**Slowly.**

| Step | What the test does | The file now holds |
|---|---|---|
| 1 | Writes an event with the step `"first"` | first |
| 2 | Keeps a copy of the file's text in `first_line` | first |
| 3 | Writes an event with the step `"second"` | first, second |
| 4 | Checks that the file still **starts with** the copy | |
| 5 | Checks that the steps are `["first", "second"]`, in that order | |

The last line uses a short way to build a list. It takes one thing from each event:

```python
diary = [{"step": "first", "cost": 0}, {"step": "second", "cost": 0}]
print([e["step"] for e in diary])
```
```text
['first', 'second']
```

**Why two checks?** They catch different things. Step 4 proves that the old line wasn't changed by even one letter. Step 5 proves that the new line really arrived, after the old one.

**If your code gets it wrong.**

| Mistake | What happens | What you see |
|---|---|---|
| Opening the file with `"w"` (write) when you need `"a"` (append) | `"w"` empties the file first, so only "second" is left | `assert False`, from the `startswith` line |
| Forgetting the line break at the end of each event | Both events end up glued together on one line | `JSONDecodeError: Extra data` |

Both mistakes also break promise 11, which reads two diary lines.

#### Promise 4: the folder is made if needed

**The story.** It's the first day of a new course. There's no folder for it yet. A good helper makes the folder and starts the diary. They don't come back and say "I couldn't write anything, there was no folder".

```python
def test_missing_run_folder_is_created(tmp_path):
    write(tmp_path / "runs" / "abc")
    assert (tmp_path / "runs" / "abc" / "trace.jsonl").exists()
```

**Slowly.**

1. `tmp_path / "runs" / "abc"` is only a *location*. Writing it down doesn't create anything.
2. Neither folder exists: not `runs`, and not `abc` inside it.
3. `write(...)` is asked to put a diary there anyway.
4. `.exists()` checks that the file is now really there.

**Why it matters.** Every run gets its own new folder, such as `runs/<run_id>/`. So the first event of *every* run meets a missing folder.

**Why two missing folders, not one?** Because making one folder and making a whole chain of them are different instructions in Python. With only one missing, a half-right solution would pass.

**If your code gets it wrong.** You see `FileNotFoundError` in both cases, but the path at the end differs:

| Mistake | The path in the message ends with |
|---|---|
| Never making a folder | `runs/abc/trace.jsonl` |
| Making only the last folder | `runs/abc` |

#### Promise 5: one event stays on one line

**The story.** The diary has one rule: one event, one line. But what if the reason itself has two lines in it? The entry must still fit on one, or the next reader can't tell where it ends.

```python
def test_text_with_newlines_stays_on_one_line(tmp_path):
    write(tmp_path, reason="line one\nline two")
    assert len(read_events(tmp_path)) == 1
```

**Slowly.**

1. In Python, `\n` inside quotes means a real line break. So the reason is two lines of text.
2. The event is written. JSON has a safe way to store a line break: it writes the two characters `\` and `n`, not a real break:

    ```python
    import json

    note = {"reason": "line one\nline two"}
    print("The text itself:")
    print(note["reason"])
    print("As JSON:")
    print(json.dumps(note))
    ```
    ```text
    The text itself:
    line one
    line two
    As JSON:
    {"reason": "line one\nline two"}
    ```

3. `len(...)` counts the events that come back. It must be 1.

**Why it matters.** Text from web pages and models is full of line breaks. This will happen all the time.

**If your code gets it wrong.** `json.dumps` does the right thing without any effort from you. The mistake is building the line by hand, gluing pieces of text together. Then the real line break splits the entry, and reading it gives `JSONDecodeError: Unterminated string`: the first line stops in the middle of a sentence.

#### Promise 6: a bad entry leaves no mess

**The story.** Your helper starts writing an entry and finds halfway through that it can't be written. The diary must not be left with half a sentence. Either the whole entry goes in, or none of it.

```python
def test_unsaveable_value_fails_and_leaves_earlier_lines_intact(tmp_path):
    write(tmp_path)
    before = (tmp_path / "trace.jsonl").read_text()
    with pytest.raises(TypeError):
        write(tmp_path, inputs={"oven": object()})
    assert (tmp_path / "trace.jsonl").read_text() == before
```

**Slowly.**

1. One good event goes in, and `before` keeps a copy of the file.
2. Now a bad one. `object()` is an empty Python thing with no text or number in it, so JSON has no way to write it down.
3. `with pytest.raises(TypeError):` turns the usual rule around. It says "the code inside **must** fail, with this kind of error". No error means the test fails.
4. Afterwards, the file must equal `before` exactly.

**Two promises in one test:**

```mermaid
flowchart TD
    bad["An event that<br/>can't be saved"]:::input --> e{"Is there a<br/>TypeError?"}:::work
    e -->|no: it was hidden| f1["Fail"]:::bad
    e -->|yes| m{"Is the file exactly<br/>as before?"}:::work
    m -->|no: half a line was added| f2["Fail"]:::bad
    m -->|yes| p["Pass"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**Why it matters.** Half a line can't be read as JSON. One bad entry could stop you from reading the diary at all.

**If your code gets it wrong.** The mistake is about order. If you open the file and turn the event into JSON *while* writing, the first part is already in the file when the error comes. In my scratch copy, the file ended with this scrap:

```text
"inputs": {"oven": 
```

The question to ask yourself: which should come first, turning the event into text or opening the file?

### Group 3: the pretend equipment (`test_llm.py`)

**What this group is about.** From here on we test the helper, `call_llm`. That needs someone to answer the questions. The real tutor, a language model, is a poor choice for practice:

| The real tutor... | The friend playing the tutor... |
|---|---|
| costs money every time | is free |
| needs the internet | works offline |
| words its answer differently each time | always says "A wheel." |
| won't refuse just because you want to test a refusal | refuses on request |
| won't help you check how often they were asked | counts every question |

This group has **no tests and no promises**. It's the equipment every later group uses, so it's worth knowing well.

#### The imports and a pretend request

```python
"""Acceptance tests for section 02: the model wrapper. No network and no money: `send` is fake."""
import json

import pytest

from MindMap.llm import call_llm

REQUEST = {
    "model": "pretend-model",
    "max_tokens": 100,
    "messages": [{"role": "user", "content": "Name one part of a bicycle."}],
}
```

`REQUEST` is the question every test asks. It has the same parts as a real one:

| Part | Value | Meaning |
|---|---|---|
| `model` | `"pretend-model"` | Who to ask. This name is invented |
| `max_tokens` | `100` | The longest answer allowed |
| `messages` | one message from the user | The question itself |

Capital letters are a habit that means "this is fixed; don't change it".

#### The friend who plays the tutor

```python
class FakeSend:
    """Stands in for the real API and counts how often it is used."""

    def __init__(self, stop_reason="end_turn"):
        self.calls = 0
        self.stop_reason = stop_reason

    def __call__(self, request):
        self.calls += 1
        return {
            "content": [
                {"type": "thinking", "thinking": ""},
                {"type": "text", "text": "A wheel."},
            ],
            "stop_reason": self.stop_reason,
            "usage": {"input_tokens": 1000, "output_tokens": 500},
        }
```

This is your friend playing the tutor. Whatever you ask, they text back the same answer. They also keep a tally of how many questions they got. There are two moments to understand:

**Moment 1: the friend agrees to play.** `send = FakeSend()` runs `__init__`. The tally starts at 0. The friend also remembers how the answers should end, normally `"end_turn"`, which means "finished properly".

**Moment 2: the friend gets a question.** `send(request)` runs `__call__`. That adds 1 to the tally and sends back the fixed reply.

`__call__` is the unusual part. It lets you use an *object* as if it were a *function*. Here is a tiny version:

```python
class Doorbell:
    def __init__(self):
        self.rings = 0

    def __call__(self):
        self.rings += 1
        return "ding"

bell = Doorbell()
print(bell.rings)
bell()
bell()
print(bell.rings)
```
```text
0
2
```

`bell()` looks like a function call, but `bell` can also remember things. An ordinary function has no simple place to keep a count.

**What the reply contains, and why:**

| Part of the reply | Why it's there |
|---|---|
| A `thinking` block first | Real replies can start with one. It catches code that grabs the first block without looking |
| Then a `text` block, `"A wheel."` | The answer your code must find |
| `stop_reason` | How the answer ended. Group 7 changes this |
| `usage`: 1000 in, 500 out | For working out the cost. The two numbers differ on purpose, so swapping them is noticed |

**Trap.** The reply's shape was copied from the real one by hand. Your first real call is the check that they agree.

#### Two helpers

```python
def ask(run_dir, send, request=REQUEST, **changes):
    settings = {
        "step": "extract",
        "reason": "need one part",
        "input_usd_per_mtok": 2.0,
        "output_usd_per_mtok": 10.0,
        "max_usd": 1.0,
    } | changes
    return call_llm(run_dir, request, send=send, **settings)


def events(run_dir):
    return [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines()]
```

**`ask` is a shortcut for "ask the usual question, in the usual way".** `call_llm` needs many inputs, and most tests don't care about them. `ask` fills in the usual ones:

| Setting | Usual value | In the story |
|---|---|---|
| `step`, `reason` | `"extract"`, `"need one part"` | What to write in the diary |
| `input_usd_per_mtok` | `2.0` | Pretend price for a million tokens in |
| `output_usd_per_mtok` | `10.0` | Pretend price for a million tokens out |
| `max_usd` | `1.0` | The limit: one dollar |

A test then mentions only what is *special* about it. `ask(tmp_path, send, max_usd=0.0)` means "the usual, but with no money".

`events` reads the diary, exactly like `read_events` in group 2.

### Group 4: does one normal call do its whole job?

**What this group is about.** One question, one answer, nothing going wrong. Even then, the helper has **four jobs**. This group has one test for each:

```mermaid
flowchart TD
    ask["One normal call<br/>ask(tmp_path, FakeSend())"]:::input --> a["<b>7.</b> Hand back<br/>the answer"]:::work
    ask --> b["<b>8.</b> Work out<br/>the cost"]:::work
    ask --> c["<b>9.</b> Keep a copy<br/>of the exchange"]:::work
    ask --> d["<b>10.</b> Write it<br/>in the diary"]:::work
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
```

**Why four tests, when they all make the same call?** So that a failure tells you *which job* is broken. One big test would stop at the first problem and hide the rest.

**When they pass:** all four at stage B.

#### Promise 7: you get the answer, not the thinking

**The story.** The tutor's message has two parts: some thinking out loud, then the answer, "A wheel." You asked for the answer. The helper should bring you just that.

```python
def test_returns_only_the_text_and_the_counts(tmp_path):
    answer = ask(tmp_path, FakeSend())
    assert answer.text == "A wheel."
    assert (answer.input_tokens, answer.output_tokens) == (1000, 500)
    assert answer.stop_reason == "end_turn"
    assert answer.replayed is False
```

**Slowly.** The pretend reply has a lot in it. Your code must pick out the right pieces:

| In the reply | Must end up as |
|---|---|
| The `text` block: `"A wheel."` | `answer.text` |
| The `thinking` block | Nowhere. It isn't the answer |
| `usage`: 1000 in | `answer.input_tokens` |
| `usage`: 500 out | `answer.output_tokens` |
| `stop_reason`: `"end_turn"` | `answer.stop_reason` |
| Not in the reply | `answer.replayed`, which must be `False` because this was a new call |

The second `assert` compares two numbers at once by putting them in pairs: `(1000, 500)`. The order counts, so swapped numbers don't match.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Taking the first block of the reply | `KeyError: 'text'`, because a thinking block has no `text`. Eight tests fail at once |
| Swapping the two counts | `assert (500, 1000) == (1000, 500)` |
| Saying a new call was a replay | `assert True is False` |

#### Promise 8: the cost is right

**The story.** The tutor charges one price for reading your message and a higher one for writing back. The helper must count both, each at its own price.

```python
def test_cost_uses_both_prices(tmp_path):
    # 1000 * 2 / 1,000,000  +  500 * 10 / 1,000,000
    assert ask(tmp_path, FakeSend()).cost_usd == pytest.approx(0.007)
```

**Slowly.** Prices are per *million* tokens, so you divide by a million:

| | Tokens | Price per million | Cost |
|---|---|---|---|
| In | 1000 | 2.00 | 1000 × 2 ÷ 1,000,000 = 0.002 |
| Out | 500 | 10.00 | 500 × 10 ÷ 1,000,000 = 0.005 |
| **Total** | | | **0.007** |

**Why `pytest.approx` and not plain `0.007`?** Computers store decimals with tiny errors:

```python
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
```
```text
0.30000000000000004
False
```

`approx` means "so close that the difference doesn't matter". Without it, correct code could fail.

**If your code gets it wrong.** The wrong number tells you which mistake you made:

| Mistake | You get |
|---|---|
| Using the input price for both | `0.003` |
| Swapping the two prices | `0.011` |
| Forgetting to divide by a million | `7000.0`. Seven thousand dollars for one small question! |

#### Promise 9: the question and the reply are both kept

**The story.** The helper keeps the whole chat, not just the tutor's side. If you find a note next month that says only "A wheel.", it's useless. What was the question?

```python
def test_request_and_response_are_saved(tmp_path):
    ask(tmp_path, FakeSend())
    [saved] = (tmp_path / "llm").glob("*.json")
    exchange = json.loads(saved.read_text())
    assert exchange["request"] == REQUEST
    assert exchange["response"]["stop_reason"] == "end_turn"
```

**Slowly.**

1. One call is made. The test doesn't keep the answer, because here it only cares about the file.
2. `(tmp_path / "llm")` is the folder where copies go.
3. `.glob("*.json")` finds every file there whose name ends in `.json`. The `*` means "anything". The real name is a long fingerprint, such as `0adab544...json`, and the test doesn't need to know it.
4. `[saved] = ...` insists on exactly one file. One call makes one copy.
5. The file is read back into a dictionary with two halves:

| Half | What the test checks |
|---|---|
| `exchange["request"]` | Equals `REQUEST`, all of it |
| `exchange["response"]` | Ends with `"end_turn"`, as a sign that the reply is there |

**Why it matters.** This is the "no black boxes" promise. For any answer you can open one file and see exactly what was asked and what came back.

**If your code gets it wrong.** Saving only the reply gives `KeyError: 'request'`: there is no such half in the file.

#### Promise 10: the call is in the diary

**The story.** The saved chat shows *what* was said. The diary says *why* you asked, and what it cost.

```python
def test_call_is_traced(tmp_path):
    ask(tmp_path, FakeSend())
    [event] = events(tmp_path)
    assert event["step"] == "extract"
    assert event["reason"] == "need one part"
    assert event["cost_usd"] == pytest.approx(0.007)
```

**Slowly.**

1. One call is made. Nobody tells the test to write in the diary: `call_llm` must do that itself, using your `write_trace_event`.
2. `[event] = events(tmp_path)` insists on exactly one line for one call.
3. The step and reason must be the ones `ask` passed in, not something invented.
4. The cost in the diary must be the real cost.

**Promise 8 already checked the cost. Why again?** Because it lives in two places: in the answer you get back, and in the diary. One can be right while the other is wrong.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Never writing the event | `FileNotFoundError`, because there is no diary file to read |
| Writing it without the cost | `assert 0.0 == 0.007`. The cost quietly became the default, zero |

### Group 5: do we ever pay twice?

**What this group is about.** Suppose you ask the helper something the tutor has already answered. A good helper says "we have that one" and gives you the saved answer. It would be silly to pay again. You'll meet this all the time: you'll run your code again and again while building. If the question hasn't changed, paying again is waste. So before asking, the code looks for a saved copy. Using the saved copy is called a **replay**.

It has to be right in *both directions*. Two different things can go wrong:

- **It misses a match.** The same question is treated as new, and you pay twice.
- **It sees a match that isn't there.** A new question gets an old answer. This is worse, because you wouldn't notice.

```mermaid
flowchart TD
    first["First request"]:::input --> second{"How does the second<br/>request compare?"}:::work
    second -->|"<b>11.</b> identical"| r["Replay<br/>1 call in total"]:::good
    second -->|"<b>12.</b> same content,<br/>different key order"| r
    second -->|"<b>13.</b> something changed"| n["New call<br/>2 calls in total"]:::work
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
```

Promises 11 and 12 guard against missing a match. Promise 13 guards against a false one.

**All three work the same way.** They make *one* `FakeSend`, use it for *two* questions, and read its tally, `send.calls`. That's why the tests say `send = FakeSend()` on a line of its own: they need to look at `send.calls` afterwards.

**When they pass:** 13 already at stage B, since code with no replays sends everything. 11 and 12 at stage C.

#### Promise 11: an identical question is free

**The story.** You ask, "Name one part of a bicycle." Later you forget, and ask it again. The helper looks in the saved answers and doesn't text the tutor.

```python
def test_same_request_is_replayed_for_free(tmp_path):
    send = FakeSend()
    ask(tmp_path, send)
    again = ask(tmp_path, send)
    assert send.calls == 1
    assert again.replayed is True
    assert again.cost_usd == 0.0
    assert again.text == "A wheel."
    assert len(events(tmp_path)) == 2
```

**Slowly.**

| Moment | `send.calls` | Lines in the diary | What you get back |
|---|---|---|---|
| At the start | 0 | 0 | |
| After the first `ask` | 1 | 1 | "A wheel.", cost 0.007 |
| After the second `ask` | **still 1** | **2** | "A wheel.", cost **0**, `replayed` is `True` |

The test keeps only the second answer, as `again`, because that's the interesting one. Then it makes five checks:

1. The tally is 1: the tutor wasn't texted the second time.
2. `again.replayed` is `True`: the answer says honestly where it came from.
3. `again.cost_usd` is 0: you didn't pay.
4. `again.text` is still "A wheel.": free, but not empty.
5. There are two diary lines.

**Why two diary lines, if the second was free?** Because it still *happened*. The diary records what the app did, not just what it paid for.

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| Never looking for a saved copy | `assert 2 == 1`: two calls |
| Charging for the replay | `assert 0.007 == 0.0` |
| Not writing the replay in the diary | `assert 1 == 2`: only one line |

#### Promise 12: the order of the parts doesn't matter

**The story.** "Help me with maths, on Monday" and "On Monday, help me with maths" are the same request. The helper shouldn't treat the second as new just because the parts are swapped.

```python
def test_key_order_does_not_change_the_cache_key(tmp_path):
    send = FakeSend()
    ask(tmp_path, send)
    ask(tmp_path, send, request=dict(reversed(list(REQUEST.items()))))
    assert send.calls == 1
```

**Slowly.** The hard line is the one that turns the request back to front. Here are its steps on something smaller:

```python
lesson = {"subject": "maths", "day": "Monday"}

pairs = list(lesson.items())
print(pairs)

backwards = dict(reversed(pairs))
print(backwards)

print(backwards == lesson)
```
```text
[('subject', 'maths'), ('day', 'Monday')]
{'day': 'Monday', 'subject': 'maths'}
True
```

Python itself says the two are equal. So the second question *is* the same question, and the tally must stay at 1.

**Why would this ever go wrong?** Because the code compares *fingerprints*, not dictionaries, and a fingerprint is made from text. Written as text, the two versions look different, so they'd get different fingerprints. Lecture 02, section 5.9, shows the cure: always write the keys in the same order.

**If your code gets it wrong.** Leaving out `sort_keys=True` gives `assert 2 == 1`. You paid twice for one question.

#### Promise 13: a changed question is a new question

**The story.** "Explain this in one sentence" and "explain this in a page" are different requests, even about the same thing. The helper mustn't hand you the one-sentence answer from last week.

```python
def test_a_changed_request_is_sent_again(tmp_path):
    send = FakeSend()
    ask(tmp_path, send)
    ask(tmp_path, send, request=REQUEST | {"max_tokens": 200})
    assert send.calls == 2
```

**Slowly.**

1. The first question allows up to 100 tokens.
2. `REQUEST | {"max_tokens": 200}` makes a *copy* with one thing changed. `REQUEST` itself stays as it was.
3. The tally must reach 2: the tutor was asked both times.

**Why change `max_tokens` and not the question?** Because it's the sneaky case. The words are identical, so careless code would call it a match. But more room can give a different answer: the first might have been cut short.

**If your code gets it wrong.** Making the fingerprint from the messages alone gives `assert 1 == 2`. You asked something new and got an old answer.

### Group 6: does the spending limit hold?

**What this group is about.** You give the helper a fixed budget for the tutor. When it's used up, no more questions. Two rules are tested, and they pull in opposite directions:

| Rule | Promise |
|---|---|
| With no money left, **don't** text the tutor | 14 |
| With no money left, you **may** still read the saved answers | 15 |

A limit that's too weak breaks the first. A limit that's too strict breaks the second. You need both tests to find the middle.

**When they pass:** promise 15 at stage C, before there is a limit at all. Promise 14 at stage D. The real danger to promise 15 comes *at* stage D: put the new check in the wrong place, and a test that was passing will fail.

#### Promise 14: no money means no call

**The story.** The budget is used up. The helper must stop *before* texting the tutor, and note in the diary that they stopped. Texting first and then saying "oh, we had no money" is no help: the bill is on its way.

```python
@pytest.mark.parametrize(("max_usd", "spent_usd"), [(0.0, 0.0), (1.0, 1.0)])
def test_no_budget_means_no_call(tmp_path, max_usd, spent_usd):
    send = FakeSend()
    with pytest.raises(RuntimeError):
        ask(tmp_path, send, max_usd=max_usd, spent_usd=spent_usd)
    assert send.calls == 0
    assert len(events(tmp_path)) == 1  # the refusal is recorded
```

**Slowly, starting at the top.** `@pytest.mark.parametrize` means "run this test once for each row". The first part names the inputs, and the list gives the rows. So this is one piece of code, but **two** tests:

| Run | Limit (`max_usd`) | Already spent (`spent_usd`) | The situation |
|---|---|---|---|
| 1 | 0.0 | 0.0 | Spending is switched off |
| 2 | 1.0 | 1.0 | The money has all been used |

Each run then does this:

1. Makes a new `FakeSend`, with its tally at 0.
2. Asks a question. Inside `pytest.raises(RuntimeError)`, the call *must* fail.
3. Checks that `send.calls` is 0.
4. Checks that there is one line in the diary: the refusal itself.

**The most important line is `send.calls == 0`.** An error alone proves little. If your code sends first and complains afterwards, you get the right error *and* the bill.

**Why are both rows exactly on the limit?** Because the edge is where mistakes hide. "Have I spent *more than* the limit?" sounds right, but with 1.0 spent out of 1.0 the answer is no, and the call goes through. The question should be "have I *reached* the limit?"

**If your code gets it wrong.**

| Mistake | What you see |
|---|---|
| No check at all | `DID NOT RAISE RuntimeError` |
| Using `>` when you need `>=` | The same: `DID NOT RAISE RuntimeError` |
| Checking after the call | `assert 1 == 0`: the call was made |
| Not writing the refusal down | `FileNotFoundError`: there is no diary |

#### Promise 15: free things are allowed with no money left

**The story.** The budget is used up, but the answer is already saved. Reading it again costs nothing, so the helper should just give it to you.

```python
def test_replay_works_with_no_budget(tmp_path):
    send = FakeSend()
    ask(tmp_path, send)
    assert ask(tmp_path, send, max_usd=0.0).replayed is True
```

**Slowly.**

1. The first `ask` uses the usual limit of one dollar. It works, and a copy is saved.
2. The second `ask` is the same question with `max_usd=0.0`: no money at all.
3. There must be no error, and the answer must be marked as a replay.

**This test is really about order.** Two questions must be asked in the right sequence:

```mermaid
flowchart TD
    q["The same question,<br/>with no money"]:::input --> right["Right order:<br/>look in the saved answers first"]:::work
    q --> wrong["Wrong order:<br/>check the budget first"]:::work
    right --> ok["Found it. Free answer"]:::good
    wrong --> no["No money left. Refused,<br/>though the answer was there"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**Why it matters.** The project starts with a limit of zero. You can still study and repeat a saved run without any risk of spending.

**If your code gets it wrong.** Checking the budget first makes your own `RuntimeError` appear in this test, where no error was expected.

### Group 7: what if the answer is unfinished?

**What this group is about.** So far the tutor has always finished the message. Sometimes a real one doesn't. In the code, `stop_reason` tells you how the message ended:

| `stop_reason` | What happened | Can you use the answer? |
|---|---|---|
| `"end_turn"` | It finished | Yes |
| `"max_tokens"` | It ran out of room and was cut off | No, part is missing |
| `"refusal"` | It declined to answer | No |
| `"tool_use"` | It paused to ask *your code* to look something up | Not yet, there's no final answer |

These are the ones to know now. The full list is in lecture 02, section 5.2, and in [Anthropic's guide to stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons).

**Is `tool_use` a failure?** Not really. The tutor is saying, "Look this up for me, then I'll finish." But that only happens if you offered tools, and in section 02 we never do. So for now `call_llm` treats it like every other reason except `end_turn`: an error. When you build the agent in section 08, it becomes a normal reply. You'll then change the code, and take `"tool_use"` out of the test below.

The danger is that a cut-off answer still *looks* like an answer. If the code said nothing, half a list of concepts would go into your graph as if it were the whole list.

**When it passes:** at stage E, the last one.

#### Promise 16: fail loudly, but keep the evidence

**The story.** The tutor's message stops in the middle of a sentence. The helper must tell you clearly, and not pass it off as a full answer. But they still keep the message, and still note the cost, because the tutor still charged for it.

```python
@pytest.mark.parametrize("stop_reason", ["max_tokens", "refusal", "tool_use"])
def test_unfinished_answer_fails_loudly_but_is_kept(tmp_path, stop_reason):
    with pytest.raises(RuntimeError):
        ask(tmp_path, FakeSend(stop_reason))
    assert len(list((tmp_path / "llm").glob("*.json"))) == 1
    assert events(tmp_path)[0]["cost_usd"] == pytest.approx(0.007)
```

**Slowly.**

1. `parametrize` runs it three times: with `"max_tokens"`, with `"refusal"` and with `"tool_use"`. There's only one value per run this time, so it's a simple list.
2. `FakeSend(stop_reason)` makes a friend whose answers end that way. This is where moment 1 in group 3 pays off.
3. `ask(...)` must raise a `RuntimeError`: **loud**.
4. There must be one saved file: **the evidence**. `glob` finds files one at a time, so `list(...)` collects them and `len(...)` counts them.
5. The diary must show 0.007: **the bill**.

**Why the order inside your code matters.** An error stops a function immediately. Nothing after it runs. So whatever must be kept has to happen *before* the error:

```mermaid
flowchart LR
    r["Unfinished<br/>reply"]:::input --> s["Save it"]:::work --> t["Write the cost<br/>in the diary"]:::work --> e["Raise<br/>the error"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**If your code gets it wrong.** The message tells you where in that chain the error came too early:

| Mistake | What you see |
|---|---|
| Never checking `stop_reason` | `DID NOT RAISE RuntimeError`, in all three runs |
| Checking only for `"max_tokens"` | The same, in the `refusal` and `tool_use` runs |
| Checking only for `"max_tokens"` and `"refusal"` | The same, but only in the `tool_use` run. This is why there are three |
| Raising the error before saving | `assert 0 == 1`: no saved file |
| Raising it after saving, but before the diary | `FileNotFoundError`: no diary |

**The lesson from those rows.** Don't list the bad reasons one by one, because it's easy to miss one, and Anthropic adds new ones. Ask instead: "is it `end_turn`?" If not, it's an error.

**Trap.** The failed answer is now among the saved ones. Ask exactly the same thing again, and you get the same failure back. To try afresh, change the request, for example with a larger `max_tokens`. Promise 13 makes sure that counts as new.

### All 16 promises on one page

| | Promise | The one line to look at |
|---|---|---|
| 1 | Every diary line is complete | `set(event) == {...}` |
| 2 | Times are in UTC | `before <= stamp <= datetime.now(UTC)` |
| 3 | Old lines are never touched | `.startswith(first_line)` |
| 4 | The folder is made if needed | `.exists()` |
| 5 | One event stays on one line | `len(read_events(tmp_path)) == 1` |
| 6 | A bad entry leaves no mess | `.read_text() == before` |
| 7 | You get the answer, not the thinking | `answer.text == "A wheel."` |
| 8 | The cost is right | `pytest.approx(0.007)` |
| 9 | Question and reply are both kept | `exchange["request"] == REQUEST` |
| 10 | The call is in the diary | `[event] = events(tmp_path)` |
| 11 | An identical question is free | `send.calls == 1` |
| 12 | The order of the parts doesn't matter | `send.calls == 1` |
| 13 | A changed question is new | `send.calls == 2` |
| 14 | No money means no call | `send.calls == 0` |
| 15 | Free things are allowed with no money | `.replayed is True` |
| 16 | Fail loudly, but keep the evidence | `pytest.raises(RuntimeError)`, then the two lines below it |

Promise 14 runs twice and promise 16 runs three times, which is how 16 promises make 19 tests.

### Group 8: does everyone go through the helper? (`test_import_rule.py`)

**What this group is about.** The helper keeps copies, writes the diary and watches the budget. All of that is useless if someone else in the house has the tutor's number and texts directly. No copy, no diary line, no limit.

So there's a house rule: **only the helper has the tutor's number.** In the code, the "number" is Anthropic's library, and the rule is that only `llm.py` may import `anthropic`.

```mermaid
flowchart TD
    stage["Any other file"]:::input -->|allowed| helper["<b>llm.py</b><br/>saves, writes the diary,<br/>checks the budget"]:::work
    helper --> tutor["<b>anthropic</b><br/>the tutor's number"]:::good
    stage -->|"breaks the rule"| direct["Imports anthropic itself:<br/>no copy, no diary, no limit"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**This test is different from the others.** They *run* your code and look at the result. This one never runs it. It *reads* your files, like someone checking everyone's contacts list for the tutor's number.

**When it passes:** already, today, because only `llm.py` imports `anthropic`. It isn't one of the 16 promises or the 19 tests above. It's an alarm: silent now, and it goes off if someone breaks the rule later.

#### The imports and the two locations

```python
"""Acceptance test for section 02: only llm.py may import the anthropic library."""
import ast
from pathlib import Path

SOURCE_FOLDER = Path(__file__).parent.parent / "src" / "MindMap"
ALLOWED_FILE = SOURCE_FOLDER / "llm.py"
```

- `ast` comes with Python. It reads Python code *as code*, not as plain text. More on that next.
- `__file__` is the location of this test file. Each `.parent` goes up one step: first to the `tests` folder, then to the project folder. From there we go down into `src/MindMap`.
- `ALLOWED_FILE` is the one file that may import `anthropic`.
- **Why start from `__file__`?** The test then works whichever folder your terminal is in. The rejected alternative is writing just `"src/MindMap"`, which works only from the project folder.

#### The helper function: what does a file import?

```python
def imported_libraries(file):
    """Return the names of the libraries a Python file imports."""
    names = set()
    for node in ast.walk(ast.parse(file.read_text())):
        if isinstance(node, ast.Import):
            for item in node.names:
                names.add(item.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add(node.module.split(".")[0])
    return names
```

First, a tiny version of the idea. `ast.parse` turns code into a tree of parts, and `ast.walk` visits every part:

```python
import ast

code = """
import json
from pathlib import Path
# import secrets
"""

for part in ast.walk(ast.parse(code)):
    print(type(part).__name__)
```
```text
Module
Import
ImportFrom
alias
alias
```

Look at what came out. There's one `Import`, for `import json`, and one `ImportFrom`, for `from pathlib import Path`. `Module` is the whole file, and each `alias` is a name being imported. The comment isn't there at all, because it isn't code.

**Slowly.**

1. `names = set()` starts an empty collection. A set keeps each name once.
2. `file.read_text()` gets the file's text, `ast.parse` turns it into parts, and the loop visits each one.
3. `isinstance(node, ast.Import)` asks "is this part an `import ...` line?" One line can import several things, as in `import json, math`, so there's a small loop inside.
4. `.split(".")[0]` keeps the part before the first dot. `anthropic.types` becomes `anthropic`, so importing a piece of the library counts too.
5. `ast.ImportFrom` is the other kind of line, `from ... import ...`.
6. `node.level == 0` skips lines such as `from . import merge`. The dot means "from my own folder", so that isn't an outside library.

**Why not just search the text for `import anthropic`?** That's the rejected alternative, and it's wrong in both directions. It would miss `from anthropic import Anthropic`. And it would complain about a harmless comment such as `# never import anthropic here`.

#### The test itself

```python
def test_only_llm_py_imports_anthropic():
    files = list(SOURCE_FOLDER.rglob("*.py"))
    assert ALLOWED_FILE in files  # we are looking in the right folder
    rule_breakers = [
        str(file.relative_to(SOURCE_FOLDER))
        for file in files
        if file != ALLOWED_FILE and "anthropic" in imported_libraries(file)
    ]
    assert rule_breakers == []
```

**The story.** Go through everyone's contacts. Make a list of anyone who has the tutor's number and shouldn't. The list must be empty.

**Slowly.**

1. `rglob("*.py")` finds every Python file in the folder *and in all its subfolders*. (`glob`, which you met in promise 9, looks in one folder only.)
2. `assert ALLOWED_FILE in files` checks that we're looking in the right place. If the folder were ever moved, the test would find no files, so no rule-breakers, and pass without checking anything. This line prevents that.
3. `rule_breakers = [...]` builds a list. Read it from the middle: go through each `file`, keep it only **if** it isn't `llm.py` **and** it imports `anthropic`, and note its location.
4. `file.relative_to(SOURCE_FOLDER)` shortens the location, for example to `pipeline/rank.py`.
5. The list must be empty: `[]`.

**Why collect a list, and not stop at the first one?** Because the failure message then names every file that needs fixing.

**If someone breaks the rule.** I added `import anthropic` to `schema.py` in a scratch copy:

```text
AssertionError: assert ['schema.py'] == []
```

The message names the file. I tried several versions:

| Added to a file | Caught? |
|---|---|
| `import anthropic` | Yes |
| `from anthropic import Anthropic` | Yes |
| `import anthropic.types as t` | Yes |
| `import anthropic`, hidden inside a function | Yes |
| The same, in a file in a subfolder | Yes |
| `import anthropic` in `llm.py` | Allowed |
| A comment that mentions it | Ignored, correctly |

**What it does *not* catch.**

- **Borrowing the helper's phone.** Another file could import `anthropic_send` from `llm.py` and call it directly. That skips the diary and the budget without importing `anthropic`. Always go through `call_llm`.
- **Tricks.** Python can import a library by its name as text. Nobody does that by accident, and this test is there for accidents.

### What these tests do *not* check

- **That the real API works.** Only a real call can show that.
- **That the fake looks like today's real replies.** It was copied by hand.
- **That the model's answers are any good.** The fake always says "A wheel."
- **Every other stop reason.** Three are tested. If your code checks for "anything except `end_turn`", the rest are covered too.
- **That the total across many calls stays in budget.** The caller must pass in the right `spent_usd`.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest tests/test_trace.py tests/test_llm.py -q
```

To check the import rule from group 8:

```bash
.venv/bin/python -m pytest tests/test_import_rule.py -q
```

To run just one test, which helps while building:

```bash
.venv/bin/python -m pytest tests/test_trace.py::test_timestamp_is_utc -q
```

Predict first (optional):
1. How many pass?
2. How many would fail if `call_llm` were empty and only `trace.py` were written?
3. Does any test need an API key?

Answers: (1) All 19. (2) 13, because only the 6 diary tests would pass. (3) No.

**A surprise from before the code was written.** An unwritten function contained only `raise NotImplementedError`. With that in place, the budget and unfinished-answer tests didn't complain about `NotImplementedError`. Python counts `NotImplementedError` as a kind of `RuntimeError`, so `pytest.raises(RuntimeError)` accepted it. Those tests failed a line or two later, when the other promises weren't kept. This shows why a test should check more than "some error happened".

## 4. Experiment (optional)

Put each change back afterwards.

1. In `FakeSend`, remove the `thinking` block. Do the tests notice?
2. In `FakeSend`, change `input_tokens` to 2000. What is the new cost, and how many tests fail?
3. In `trace.py`, change `"a"` to `"w"`. Which two promises break?

Answers: (1) No, they all still pass. The block is there to catch a mistake, and good code doesn't make it. (2) 0.009 dollars, and 6 tests fail: the ones that expect 1000 tokens or a cost of 0.007. (3) Promise 3 ("old lines are never touched") and promise 11, which expects two diary lines after a replay.

## 5. Explain-back checklist

- [ ] I can say why no test needs the network.
- [ ] I can say why `send` is an input.
- [ ] I can explain what `FakeSend` counts, and why that matters.
- [ ] I can say why the `object()` test matters.
- [ ] I can say why a failed answer is still saved.
- [ ] I can say why only `llm.py` may import `anthropic`, and what checks it.
- [ ] I can name one thing these tests do not prove.

Docs: [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) · [ast](https://docs.python.org/3/library/ast.html) · [tmp_path](https://docs.pytest.org/en/stable/how-to/tmp_path.html) · [raises and approx](https://docs.pytest.org/en/stable/reference/reference.html) · [parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html)
