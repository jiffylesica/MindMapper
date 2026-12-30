# Walkthrough 06: `llm.py`, the helper and the line to the tutor

*Before this: [Walkthrough 05, trace.py, the diary](../05-trace/0-overview.md) · After this: [Walkthrough 07, the section 02 tests](../07-llm-tests/0-overview.md) · [Reading guide](../../README.md)*

Covers `src/MindMap/llm.py`. Claude wrote it on 2026-12-22 at your request. The tests are explained in [walkthrough 07](../07-llm-tests/0-overview.md), groups 3 to 8. Read [walkthrough 05](../05-trace/0-overview.md) first: this file uses it.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a refusal or an error.

## 1. Purpose and big picture

### The whole idea in one minute

You have a tutor you can text, who charges for every message. A helper does the texting for you.

This file holds both parts. `call_llm` is **the helper**. `anthropic_send` is **the line to the real tutor**.

```mermaid
flowchart TD
    s1["<b>1.</b> Fingerprint<br/>the question"]:::work --> s2{"<b>2.</b> Already<br/>answered?"}:::work
    s2 -->|no| s3{"<b>3.</b> Money<br/>left?"}:::work
    s3 -->|no| refuse["Note it in the diary,<br/>then stop"]:::bad
    s3 -->|yes| s4["<b>4.</b> Text the tutor,<br/>save the chat"]:::work
    s2 -->|yes| s5["<b>5.</b> Work out the cost,<br/>write the diary"]:::work
    s4 --> s5
    s5 --> s6{"<b>6.</b> Is the answer<br/>finished?"}:::work
    s6 -->|yes| good["Bring back<br/>the answer"]:::good
    s6 -->|no| unfinished["Stop"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The code has a numbered comment for each of these six steps, so you can match the picture to the file.

| In the story | In the code |
|---|---|
| Your helper | `call_llm` |
| Texting the tutor | `send(request)` |
| The line to the real tutor | `anthropic_send` |
| The saved chats | `runs/<run_id>/llm/<fingerprint>.json` |
| The diary | `write_trace_event`, from `trace.py` |
| What the helper brings back | `LLMResponse` |

**In:** a folder, a question, who to send it to, and the money rules. **Out:** an `LLMResponse`, or an error. Along the way it writes one saved chat (if the call is new) and one diary line.

### One question, followed all the way through

We'll use the same example in every step: "Name one part of a bicycle.", asked twice, with pretend prices of 2 and 10 dollars per million tokens. The answer uses 1000 tokens in and 500 out.

| | First time | Second time |
|---|---|---|
| 1. Fingerprint | `0adab544...` | `0adab544...`, the same |
| 2. Already answered? | No | **Yes** |
| 3. Money left? | Yes | Not asked |
| 4. Text the tutor | Yes, and save the chat | Skipped |
| 5. Cost, and diary | 0.007, "called the model" | 0, "replayed the saved reply" |
| 6. Finished? | Yes | Yes |
| You get | "A wheel." | "A wheel." |

## 2. Block by block

### Four small pieces of Python this file uses

**1. An f-string puts values inside text.** Anything in curly brackets is filled in:

```python
name = "abc123"
print(f"{name}.json")
```
```text
abc123.json
```

Adding `!r` shows the value the way Python writes it, with quotes around text. That's handy in error messages:

```python
reason = "max_tokens"
print(f"stop_reason is {reason!r}")
```
```text
stop_reason is 'max_tokens'
```

**2. `A if question else B` picks one of two values:**

```python
raining = True
print("umbrella" if raining else "sunglasses")
```
```text
umbrella
```

**3. `"".join(...)` glues pieces of text together:**

```python
print("".join(["A ", "wheel", "."]))
```
```text
A wheel.
```

**4. A hash turns any text into a short fingerprint.** The same text always gives the same fingerprint. The tiniest change gives a completely different one:

```python
import hashlib

for text in ("tutor", "tutor", "Tutor"):
    print(text, hashlib.sha256(text.encode()).hexdigest()[:12])
```
```text
tutor 038740ef981a
tutor 038740ef981a
Tutor 1555a832ced6
```

`.encode()` turns the text into bytes, which is what the hash works on. `[:12]` shows only the first 12 of 64 characters.

### The header and imports

```python
"""Every question to a model goes through call_llm; only this file uses Anthropic (section 02).

Spec: docs/lectures/02-llm-client-and-trace/0-overview.md, section 7. Tests: tests/test_llm.py.
"""
import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import anthropic
from pydantic import BaseModel

from MindMap.trace import write_trace_event
```

They come in three groups, with a blank line between them:

| Group | Imports |
|---|---|
| Comes with Python | `hashlib`, `json`, `Callable`, `Path`, `Any` |
| Installed libraries | `anthropic`, `BaseModel` |
| Our own code | `write_trace_event` |

`import anthropic` is the line that only this file may have. `tests/test_import_rule.py` checks that. Importing the library doesn't need a key, and doesn't contact anyone.

**Why this way.** The rejected alternative is importing `anthropic` inside `anthropic_send`. Then the tests would run without the library installed. But it's installed anyway, and imports at the top are easier to find.

### What you get back: `LLMResponse`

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

These are the six facts the rest of the app needs. [Walkthrough 07](../07-llm-tests/0-overview.md) (group 1) explains why we have our own form, and don't pass around Anthropic's object.

**Trap.** On a replay, `input_tokens` and `output_tokens` still show the *original* call's numbers. Don't use them to work out what you spent. Use `cost_usd`, which is 0 for a replay.

### The inputs of `call_llm`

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

| Inputs | What they are for |
|---|---|
| `run_dir`, `request` | Where to save, and what to ask |
| `send` | Who gets the question: the real tutor, or a friend playing the tutor |
| `step`, `reason` | What to write in the diary |
| `input_usd_per_mtok`, `output_usd_per_mtok` | The two prices |
| `max_usd`, `spent_usd` | The limit, and what's already spent |

**Why this way.** The prices and the limit are passed in. The rejected alternative is reading `config/MindMap.toml` in here. Then every test would depend on that file. Reading the config will be the job of whoever starts a run.

### Step 1: fingerprint the question

```python
    # 1. Fingerprint the request. Sorted keys: the same request always gives the same text.
    request_text = json.dumps(request, sort_keys=True)
    fingerprint = hashlib.sha256(request_text.encode()).hexdigest()
    saved_file = run_dir / "llm" / f"{fingerprint}.json"
    trace_inputs = {"model": request["model"], "saved_file": f"llm/{fingerprint}.json"}
```

Line by line:

1. `json.dumps(request, sort_keys=True)` writes the request as text, with its keys in alphabetical order. The same request always gives the same text.
2. `hashlib.sha256(...).hexdigest()` turns that text into a 64-character fingerprint.
3. `saved_file` is where the chat *would* be saved. Nothing is created yet.
4. `trace_inputs` is what the diary will say about this question: which model, and where the full chat is kept.

**Why isn't the whole question in the diary?** Because a request can hold a whole web page. The diary stays short and points to the file.

**Two mistakes stop here, before any money is spent.** If the request can't be written as JSON, line 1 fails. If it has no `"model"`, line 4 fails.

**Why this way.** The rejected alternative is naming files by number: `1.json`, `2.json`. To find out whether a question had been asked before, you'd have to open every one.

### Step 2: has it been answered already?

```python
    # 2. Look for a saved reply. This comes before the budget check because replays are free.
    replayed = saved_file.exists()
    if replayed:
        response = json.loads(saved_file.read_text())["response"]
    else:
```

- `saved_file.exists()` is either `True` or `False`. We keep the answer in `replayed`, because steps 5 and 6 need it too.
- If the file is there, read it, turn it back into a dictionary, and take the `"response"` half.
- `else:` means "there's no saved answer". Steps 3 and 4 are inside it.

**After this point, the code doesn't care where `response` came from.** A saved one and a new one have the same shape, so steps 5 and 6 are written only once.

**Why this way.** The rejected alternative is checking the budget first. Then an empty budget would block answers you already own.

### Step 3: is there money left?

```python
        # 3. Check the budget before spending anything.
        if spent_usd >= max_usd:
            write_trace_event(
                run_dir,
                step=step,
                decided_by="code",
                decision="refused to call the model: budget used up",
                reason=reason,
                inputs=trace_inputs,
                outputs={"spent_usd": spent_usd, "max_usd": max_usd},
            )
            raise RuntimeError(f"Budget used up: spent {spent_usd} of {max_usd} dollars")
```

This is inside the `else`, so it only happens when there's no saved answer.

1. `spent_usd >= max_usd` asks "have I *reached* the limit?" With `>`, spending 1.00 out of 1.00 would still allow one more call.
2. The refusal goes in the diary, with both amounts. `cost_usd` isn't given, so it's 0.
3. `raise` stops the function. `send` is never reached.

The diary line looks like this (one line in the file; the fingerprint is shortened here):

```json
{"timestamp": "2026-12-22T21:30:34.877409+00:00", "step": "extract", "decided_by": "code", "decision": "refused to call the model: budget used up", "reason": "need one part", "inputs": {"model": "pretend-model", "saved_file": "llm/0adab544....json"}, "outputs": {"spent_usd": 0.0, "max_usd": 0.0}, "cost_usd": 0.0}
```

**Why this way.** The rejected alternative is returning an empty answer. The next stage might carry on with nothing, and you'd wonder why your map is blank.

### Step 4: ask, then save at once

```python
        # 4. Send the request, then save both sides of the exchange.
        response = send(request)
        saved_file.parent.mkdir(parents=True, exist_ok=True)
        saved_file.write_text(json.dumps({"request": request, "response": response}, indent=2))
```

1. `send(request)` is **the only line where money can be spent**. With `anthropic_send`, it goes to the real tutor. With `FakeSend()`, it goes to the friend.
2. The `llm` folder is made if it's missing.
3. Both halves of the chat are saved. `indent=2` spreads the JSON over several lines, so it's easy to read.

**Why save straight away?** Because you've just paid. If anything later goes wrong, the answer is already safe.

**What if `send` fails**, for example with no internet? The error stops everything right there. Nothing is saved, so the next try starts clean. Nothing goes in the diary either: see the limits below.

**Why this way.** The rejected alternative is saving only at the end, once everything has gone well. Then you'd lose exactly the replies you most need to look at.

### Step 5: the cost and the diary

```python
    # 5. Work out the cost and write the trace, even if the answer turns out to be unfinished.
    input_tokens = response["usage"]["input_tokens"]
    output_tokens = response["usage"]["output_tokens"]
    stop_reason = response["stop_reason"]
    if replayed:
        cost_usd = 0.0
    else:
        input_cost = input_tokens * input_usd_per_mtok / 1_000_000
        output_cost = output_tokens * output_usd_per_mtok / 1_000_000
        cost_usd = input_cost + output_cost
    write_trace_event(
        run_dir,
        step=step,
        decided_by="code",
        decision="replayed the saved reply" if replayed else "called the model",
        reason=reason,
        inputs=trace_inputs,
        outputs={
            "stop_reason": stop_reason,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        },
        cost_usd=cost_usd,
    )
```

This is long, but it does two things.

**First, the cost.** A replay is free. Otherwise:

| | Tokens | Price per million | Cost |
|---|---|---|---|
| `input_cost` | 1000 | 2.0 | 0.002 |
| `output_cost` | 500 | 10.0 | 0.005 |
| `cost_usd` | | | **0.007** |

`1_000_000` is just one million. Python ignores the underscores, and they make it easier to read.

**Then, the diary line.** It's written for new calls *and* replays. Only the `decision` differs, and `A if question else B` picks the right words.

**Why does this come before checking the answer?** An unfinished answer costs money too. If step 6 came first, its error would stop the function and the cost would never be recorded.

**Why this way.** The rejected alternative is one long line for the cost. Three short lines are easier to check by hand.

### Step 6: only a finished answer may be used

```python
    # 6. Only a finished answer may be used.
    if stop_reason != "end_turn":
        raise RuntimeError(f"Unfinished answer: stop_reason is {stop_reason!r}, see {saved_file}")
    text = "".join(block["text"] for block in response["content"] if block["type"] == "text")
    return LLMResponse(
        text=text,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        stop_reason=stop_reason,
        cost_usd=cost_usd,
        replayed=replayed,
    )
```

1. If the reason is anything except `"end_turn"`, stop. The message names the reason and the file, so you can go and look:

    ```text
    Unfinished answer: stop_reason is 'max_tokens', see runs/practice/llm/0adab544....json
    ```

2. Otherwise, collect the answer. Read the `"".join(...)` line from the middle: go through each block, keep it only **if** it's marked `text`, take its text, and glue the pieces together. Thinking blocks are skipped.
3. Fill in the six boxes of `LLMResponse` and hand it back. Pydantic checks the types.

**Why glue the pieces?** An answer can come in more than one text block. The rejected alternative is taking only the first, which could quietly lose the rest.

**Why not list the bad reasons?** Because new ones get added. "Anything except finished" covers those too.

### The line to the real tutor: `anthropic_send`

```python
def anthropic_send(request: dict[str, Any]) -> dict[str, Any]:
    """Send one request to the Claude API and return the response as a plain dict."""
    client = anthropic.Anthropic()
    message = client.messages.create(**request)
    return message.to_dict()
```

1. `anthropic.Anthropic()` makes the object that talks to Anthropic. It looks for your key in your environment. The key never appears in the code.
2. `client.messages.create(**request)` sends the question. `**` spreads the dictionary into named inputs, so `{"max_tokens": 100}` becomes `max_tokens=100`.
3. `.to_dict()` turns Anthropic's own object into a plain dictionary. That can be saved as JSON, and it has the same shape as the pretend reply.

**Why this way.** The rejected alternative is writing our own retry loop here. The library already retries when the connection drops.

### You don't have a key yet: what happens?

**Almost everything still works.** All the tests pass, because they use the friend.

If you use `anthropic_send` without a key, the library stops *before* sending anything:

```text
TypeError: Could not resolve authentication method. Expected one of api_key, auth_token, or credentials to be set. ...
```

I tried this. No file was saved, so when you do have a key, the same question works normally.

**What has been checked, and what hasn't.** I ran `anthropic_send` through the real library, connected to a pretend server on this machine:

| Checked | Not checked |
|---|---|
| The question goes to the right address, unchanged | That a real key is accepted |
| The reply comes back as a plain dictionary | What a real model answers |
| `call_llm` can read, save and replay it | Real prices |

The first real call will settle the rest. Lecture 02, section 5.4, explains how to set up a key, and section 10 covers the first call.

### What this file does *not* do

- **It doesn't add up your spending.** It only compares the `spent_usd` you give it. Whoever makes several calls must keep the total.
- **It can go over the limit by one call,** because the cost is only known afterwards.
- **It doesn't write failed calls in the diary.** If the internet is down, you see an error, but there's no diary line about it.
- **It doesn't notice an empty answer.** If the model finishes properly but says nothing, `text` is `""`. The stage that uses the answer has to notice.
- **It doesn't handle tools.** `tool_use` is an error until section 08.
- **It doesn't judge the answer.** Checking excerpts against the page comes in section 05.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest tests/test_llm.py tests/test_import_rule.py -q
```

You can also watch the helper at work, with no key and no cost. Start Python:

```bash
.venv/bin/python
```

Then paste this and press Enter. It asks the same question twice:

```python
from pathlib import Path
from MindMap.llm import call_llm

def pretend_tutor(request):
    print("(the tutor was texted)")
    return {
        "content": [{"type": "text", "text": "A wheel."}],
        "stop_reason": "end_turn",
        "usage": {"input_tokens": 1000, "output_tokens": 500},
    }

folder = Path("runs/practice")
question = {
    "model": "pretend-model",
    "max_tokens": 100,
    "messages": [{"role": "user", "content": "Name one part of a bicycle."}],
}
settings = {
    "send": pretend_tutor,
    "step": "practice",
    "reason": "to see how it works",
    "input_usd_per_mtok": 2.0,
    "output_usd_per_mtok": 10.0,
    "max_usd": 1.0,
}

for attempt in ("first", "second"):
    answer = call_llm(folder, question, **settings)
    print(attempt, "->", answer.text, answer.cost_usd, answer.replayed)
```

Predict first (optional):
1. How many times will you see "(the tutor was texted)"?
2. How many lines will `runs/practice/trace.jsonl` have, and how many files will be in `runs/practice/llm/`?
3. What changes if you run the whole thing again?

Answers: (1) Once. The output is:

```text
(the tutor was texted)
first -> A wheel. 0.007 False
second -> A wheel. 0.0 True
```

(2) Two lines and one file. Open both: this is the diary and the saved answers, side by side. (3) The tutor isn't texted at all, because the answer is already on disk. The diary grows to four lines, and there's still one file.

## 4. Experiment (optional)

Make one change in `llm.py`, run the tests, then put it back.

1. Remove `, sort_keys=True`.
2. Change `>=` to `>` in the budget check.
3. Move the two lines of the `stop_reason` check up, to just before the `write_trace_event(` call in step 5.

Answers: (1) 1 fails: the key-order test, with `assert 2 == 1`. (2) 2 fail: both budget tests, with `DID NOT RAISE RuntimeError`. (3) 3 fail: all three unfinished-answer tests, with `FileNotFoundError`, because the diary was never written.

## 5. Explain-back checklist

- [ ] I can walk through the six steps, for a new question and for a repeated one.
- [ ] I can point to the only line where money can be spent.
- [ ] I can say why the saved copy is checked before the budget.
- [ ] I can say why the diary is written before the answer is checked.
- [ ] I can explain the difference between `call_llm` and `anthropic_send`.
- [ ] I can say what happens without a key.
- [ ] I can name two things this file doesn't do.

Docs: [Messages API](https://platform.claude.com/docs/en/api/messages) · [Python SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python) · [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) · [hashlib](https://docs.python.org/3/library/hashlib.html)
