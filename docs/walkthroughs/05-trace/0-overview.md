# Walkthrough 05: `trace.py`, the diary

*Before this: [Lecture 02, Talking to a language model, and keeping receipts](../../lectures/02-llm-client-and-trace/0-overview.md) · After this: [Walkthrough 06, llm.py, the helper and the line to the tutor](../06-llm/0-overview.md) · [Reading guide](../../README.md)*

Covers `src/MindMap/trace.py`. Claude wrote it on 2026-12-22 at your request. The tests are explained in [walkthrough 07](../07-llm-tests/0-overview.md), group 2.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a failure.

## 1. Purpose and big picture

### The whole idea in one minute

Your helper keeps a diary. Each time something happens, they write one line at the bottom of the page. They never rub anything out.

This file has one function, `write_trace_event`, and it writes that one line:

```mermaid
flowchart TD
    details["What happened,<br/>why, what it cost"]:::input --> build["<b>1.</b> Add the time"]:::work
    build --> text["<b>2.</b> Turn it into<br/>one line of text"]:::work
    text -->|it worked| folder["<b>3.</b> Make the folder<br/>if it's missing"]:::work
    text -->|it can't be done| stop["TypeError<br/>the diary is untouched"]:::bad
    folder --> add["<b>4.</b> Add the line to<br/>the end of trace.jsonl"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| In the story | In the code |
|---|---|
| The diary | `runs/<run_id>/trace.jsonl` |
| Writing one line | `write_trace_event(...)` |
| The date at the start of the line | `timestamp` |
| Checking the sentence makes sense before the pen touches the page | `json.dumps(event)` before the file is opened |

**In:** the run's folder and seven details. **Out:** nothing is returned. The result is one more line in a file.

**Who uses it:** `call_llm` today. Later, every stage will.

## 2. Block by block

### The header and imports

```python
"""Append-only trace.jsonl writer (section 02).

Spec: docs/lectures/02-llm-client-and-trace/0-overview.md, section 7. Tests: tests/test_trace.py.
"""
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
```

| Import | What it's for |
|---|---|
| `json` | Turning a dictionary into text |
| `UTC`, `datetime` | The current time, on the world's shared clock |
| `Path` | The location of a folder or file |
| `Any` | A label meaning "any type is fine here" |

All of these come with Python, so there's nothing to install.

**Why this way.** The rejected alternative is Python's own `logging` module. It's made for messages that people read, such as "started OK". We want events with fixed parts, which a program can read back.

### The function's inputs

```python
def write_trace_event(
    run_dir: Path,
    *,
    step: str,
    decided_by: str,
    decision: str,
    reason: str,
    inputs: dict[str, Any],
    outputs: dict[str, Any],
    cost_usd: float = 0.0,
) -> None:
    """Append one JSON line to <run_dir>/trace.jsonl with a UTC timestamp.

    Must never rewrite or truncate earlier lines.
    """
```

- `run_dir` comes first: *which* diary.
- The lone `*` means everything after it must be given by name. You write `step="bake"`, not just `"bake"`. Four of the inputs are plain text, so without names they'd be easy to mix up, and Python wouldn't notice.
- `inputs` and `outputs` are dictionaries, because each kind of step has different details to record.
- `cost_usd: float = 0.0` is the only one you may leave out. Most steps are free.
- `-> None` says the function gives nothing back.

**Why this way.** The rejected alternative is taking one ready-made dictionary. Then a caller could forget `reason`, and nobody would notice until they read the diary. With named inputs, Python stops with an error at once.

### Building the event

```python
    event = {
        "timestamp": datetime.now(UTC).isoformat(),
        "step": step,
        "decided_by": decided_by,
        "decision": decision,
        "reason": reason,
        "inputs": inputs,
        "outputs": outputs,
        "cost_usd": cost_usd,
    }
```

This puts all the details in one dictionary. Seven values are passed straight through. The eighth, `timestamp`, is made here:

```python
from datetime import UTC, datetime

moment = datetime(2026, 3, 1, 9, 30, tzinfo=UTC)
print(moment.isoformat())
```
```text
2026-03-01T09:30:00+00:00
```

- `datetime.now(UTC)` gets the current time. The toy above uses a fixed time so that its output never changes.
- `.isoformat()` turns it into standard text. JSON can't store a time, but it can store text.
- `+00:00` at the end means "no distance from UTC".

**Why this way.** The function makes the time itself. The rejected alternative is letting the caller pass it in. Then someone could forget it, or pass a time in their local zone.

**Trap.** `datetime.now()` without `UTC` looks almost the same, but the text has no `+00:00`. You could no longer tell which clock was used.

### Turning it into text, before anything else

```python
    # Turn it into text before opening the file, so a bad value can't leave half a line behind.
    line = json.dumps(event)
```

This short block is the most important one in the file. `json.dumps` gives one line of text, even if the values contain line breaks.

It can also **fail**, if a value has no JSON form. That's why it comes *before* the file is opened. Compare the two orders:

| | Text first (our code) | Open the file first |
|---|---|---|
| A good event | One line added | One line added |
| A bad event | Error; the file is untouched | Error; **half a line is left in the file** |

The two only differ when something goes wrong, so it would be easy to get this wrong and not notice.

**Why this way.** The rejected alternative is `json.dump(event, file)`, without the `s`. It writes straight into the open file, piece by piece. That's the version that leaves half a line.

### Making sure there's a folder

```python
    run_dir.mkdir(parents=True, exist_ok=True)
```

`mkdir` means "make directory", and a directory is a folder. The two settings each solve one problem:

| Setting | Without it |
|---|---|
| `parents=True` | Fails if `runs` is missing too, because it only makes the last folder |
| `exist_ok=True` | Fails if the folder is already there, which it is for every event after the first |

**Why this way.** The rejected alternative is `if not run_dir.exists(): run_dir.mkdir()`. That's more code, and it does no more.

### Adding the line

```python
    with (run_dir / "trace.jsonl").open("a") as file:
        file.write(line + "\n")
```

- `run_dir / "trace.jsonl"` joins the folder and the file name.
- `.open("a")` opens the file for **appending**: adding to the end. If the file doesn't exist, it's created.
- `with ... as file:` closes the file for you afterwards, even if there's an error.
- `line + "\n"` adds the line break, so the next event starts on a new line.

**Why this way.** The rejected alternative is reading the whole file, adding a line, and writing it all back. That touches every old line each time. A crash in the middle could lose the whole diary.

**Trap.** `"a"` and `"w"` differ by one letter. `"w"` empties the file first.

### What this file does *not* do

- **It doesn't check that the event makes sense.** `step="banana"` is written without complaint.
- **It doesn't guard against two programs writing at the same moment.** We only ever run one.
- **It doesn't limit the size.** Large things belong in their own file, with only their location in the diary. `call_llm` does exactly that.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest tests/test_trace.py -q
```

Predict first (optional):
1. How many tests pass?
2. If you call the function 3 times with the same details, how many lines are there?
3. Will those lines be identical?

Answers: (1) 6. (2) 3. It never checks for repeats, because the same thing can happen twice. (3) No. Each has its own time.

## 4. Experiment (optional)

Make one change, run both test files, then put it back:

```bash
.venv/bin/python -m pytest tests/test_trace.py tests/test_llm.py -q
```

1. Change `"a"` to `"w"`.
2. Remove `exist_ok=True`. Do you expect one failure, or many?
3. Remove `UTC` from `datetime.now(UTC)`.

Answers: (1) 2 fail: "appended not overwritten", and the replay test, which expects two diary lines. (2) Many: 18 of 19, with `FileExistsError`. The tests' folder already exists, and only the missing-folder test starts without one. (3) 1 fails: the UTC test.

## 5. Explain-back checklist

- [ ] I can say what the function adds that the caller doesn't give it.
- [ ] I can say why the text is made before the file is opened.
- [ ] I can explain `parents=True` and `exist_ok=True`.
- [ ] I can say what `"a"` does, and what `"w"` would do.
- [ ] I can name one thing this file doesn't check.

Docs: [json](https://docs.python.org/3/library/json.html) · [datetime](https://docs.python.org/3/library/datetime.html) · [pathlib](https://docs.python.org/3/library/pathlib.html)
