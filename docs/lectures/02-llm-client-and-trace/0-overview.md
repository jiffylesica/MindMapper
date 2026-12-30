# Lecture 02: Talking to a language model, and keeping receipts

*Before this: [Walkthrough 04, schema tests and toy fixtures](../../walkthroughs/04-schema-tests/0-overview.md) · After this: [Walkthrough 05, trace.py, the diary](../../walkthroughs/05-trace/0-overview.md) · [Reading guide](../../README.md)*

Standard: `docs/lecture-standard.md`. Read lecture 01 first. Plan for 3 to 5 hours of reading, notes and building.

Every toy example was run, and its real output is shown. They build on each other, so if you try them, use one Python session from top to bottom. API facts were checked against Anthropic's docs and SDK version 2.23.0 on 2026-12-21.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a stop or an error.

## 1. Where this fits

```mermaid
flowchart TD
    read["Read<br/>clean text from a page"]:::work --> extract["Extract<br/>find the concepts"]:::work
    extract --> verify["Verify, merge, graph..."]:::work
    extract <-->|asks a question,<br/>gets an answer| wrapper["<b>call_llm</b><br/>this lecture"]:::good
    wrapper --> saved["Saved letters<br/>runs/.../llm/"]:::input
    wrapper --> trace["Diary<br/>trace.jsonl"]:::input
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The extract stage needs a language model to read text and pick out concepts. This section builds the one safe way to ask it.

- **This section needs three functions:** `write_trace_event` in `src/MindMap/trace.py`, then `call_llm` and `anthropic_send` in `src/MindMap/llm.py`.
- **Already there:** 19 tests, explained in [walkthrough 07](../../walkthroughs/07-llm-tests/0-overview.md). On 2026-12-22 Claude also wrote the three functions, at your request. They're explained in [walkthrough 05](../../walkthroughs/05-trace/0-overview.md) and [walkthrough 06](../../walkthroughs/06-llm/0-overview.md).
- **Cost:** nothing. The tests use a pretend model. A real call is optional and happens only if you say so.
- **Claude Code craft:** `PLAN.md` puts CC05 (prompting) here. Ask when you want it.

## 2. What you'll be able to explain afterward

1. What goes into a model request and what comes back.
2. What a token is, and how a call's cost is worked out.
3. Why every model call goes through one function.
4. How a saved copy makes a run repeatable, and why `temperature` can't do that job.
5. What a trace is, and why it is only ever added to.

## 3. The whole idea in one minute

Imagine getting advice by post from an expert who:

- charges by the word, both for reading your letter and for writing back
- may word the answer differently each time you ask
- remembers nothing between letters

If you just post letters and keep nothing, you soon can't say what you asked, what it cost, or why your report says what it says.

So you hire a careful **secretary**. Every letter goes through them:

```mermaid
flowchart TD
    q["Your question"]:::input --> same{"Have we asked<br/>exactly this before?"}:::work
    same -->|yes| copy["Read the photocopy<br/>free"]:::good
    same -->|no| money{"Is there money<br/>left?"}:::work
    money -->|no| stop["Refuse"]:::bad
    money -->|yes| post["Post the letter,<br/>photocopy the reply"]:::work
    post --> answer["Hand over the answer"]:::good
    copy --> answer
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Whatever happens, the secretary also writes a line in a diary. **`call_llm` is that secretary.** The rest of the lecture fills in this picture, one part at a time.

| In the picture | In the code | Technical name | Section |
|---|---|---|---|
| Your letter | A dictionary | **request** | 5.1 |
| The expert's reply | Another dictionary | **response** | 5.2 |
| The bill | `usage` and two prices | **tokens**, **cost** | 5.3 |
| The account that pays | `ANTHROPIC_API_KEY` | **API key** | 5.4 |
| The secretary | `call_llm` | **wrapper** | 5.5 |
| The postal service | `send` | **injected dependency** | 5.6 |
| The diary | `trace.jsonl` | **trace** | 5.7, 5.8 |
| The photocopies | `llm/<fingerprint>.json` | **cache**, **replay** | 5.9 |
| The spending limit | `max_usd` | **budget guard** | 5.10 |

## 4. Prerequisites and words to know

- From lecture 01: Pydantic models and typed boundaries. `docs/pydantic-explained.md` is a good refresher.
- **Dictionary:** labelled values, such as `{"plant": "fern"}`.
- **JSON:** a text format for dictionaries and lists. It is how they are saved to a file or sent to another computer.
- **Network:** the connection to other computers. The tests here never use it.

## 5. Concepts

### Part A: the letter and the reply

#### 5.1 The request

**In plain English.** You fill in a letter and send it. The expert remembers nothing, so each letter has to contain everything they need to know. It is not an ongoing chat.

**The technical term.** An **API** (application programming interface) is a fixed way for one program to ask another for something. One ask is a **request**, and what comes back is the **response**. Claude's is called the **Messages API**. An **SDK** (software development kit) is a library that does the posting for you. Ours is the `anthropic` package.

**Worked example.** Here is our letter. It is only a dictionary:

```python
letter = {
    "model": "pretend-expert",
    "max_tokens": 100,
    "system": "Answer in one short sentence.",
    "messages": [{"role": "user", "content": "How often should I water a fern?"}],
}
print(letter["messages"][0]["content"])
```
```text
How often should I water a fern?
```

| Part | What it means |
|---|---|
| `model` | Which expert should answer |
| `max_tokens` | The longest reply you will pay for |
| `system` | Standing instructions |
| `messages` | The conversation so far. Here, one question from the user |

**In this project.** `call_llm` receives a dictionary like this and saves it unchanged, so you can always reread exactly what the app asked.

#### 5.2 The response

**In plain English.** The reply isn't a single piece of text. It is an envelope with several labelled sheets inside, plus a note saying why the expert stopped writing.

**The technical term.** The sheets are **content blocks**. Each has a `type`, such as `text` (the answer) or `thinking` (the model's working-out). The note is the **stop reason**.

**Worked example.** Since we don't want to pay for real letters yet, here is a pretend expert that always gives the same reply:

```python
def pretend_expert(request):
    return {
        "content": [
            {"type": "thinking", "thinking": ""},
            {"type": "text", "text": "About twice a week."},
        ],
        "stop_reason": "end_turn",
        "usage": {"input_tokens": 1200, "output_tokens": 300},
    }

reply = pretend_expert(letter)
print([block["type"] for block in reply["content"]])
```
```text
['thinking', 'text']
```

```mermaid
flowchart TD
    reply["<b>The reply</b>"]:::input --> content["content<br/>a list of sheets"]:::input
    reply --> stop["stop_reason<br/>why it ended"]:::input
    reply --> usage["usage<br/>what to bill"]:::input
    content --> t["Sheet 0: thinking<br/>not the answer"]:::work
    content --> a["Sheet 1: text<br/>'About twice a week.'"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**Trap 1: the answer may not come first.** Grabbing the first sheet looks reasonable, but the first sheet here is thinking:

```python
try:
    print(reply["content"][0]["text"])
except KeyError as error:
    print("KeyError:", error)
```
```text
KeyError: 'text'
```

So look at each sheet's label, and keep only the ones marked `text`.

**Trap 2: a reply can be unfinished without any error.** It arrives like any other reply. Only `stop_reason` gives it away:

| `stop_reason` | Meaning | Can we use it? |
|---|---|---|
| `end_turn` | The expert finished | Yes |
| `max_tokens` | Cut off at your length limit | No |
| `refusal` | The expert declined | No |
| `tool_use` | The expert is waiting for you to look something up | Not yet. There's no final answer |

In this section, anything except `end_turn` counts as a failure. `tool_use` is the odd one out, because nothing went wrong. The next two parts explain it.

**What is a "turn"?** One side's go in the conversation, as in a board game. You write: that's your turn. The expert replies: that's theirs. `end_turn` means "I've finished, over to you".

**What is `tool_use`?** Sometimes the expert writes back, "Before I can answer, please look up the opening times of the garden centre." They can't look it up themselves, so they pause and wait for you. In code, a **tool** is a function that *your* program runs when the model asks. The model only asks if your request offered it some tools.

So one question can take several calls:

```mermaid
flowchart TD
    q["Your question,<br/>plus the tools on offer"]:::input --> m["Call the model"]:::work
    m --> s{"stop_reason?"}:::work
    s -->|tool_use| t["Your code runs the tool<br/>and adds the result<br/>to the messages"]:::work
    t --> m
    s -->|end_turn| done["Final answer"]:::good
    s -->|anything else| other["Unfinished:<br/>handle it"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| Call | The model replies | `stop_reason` |
|---|---|---|
| 1 | "Please search for this" | `tool_use` |
| 2 | "Please fetch this page" | `tool_use` |
| 3 | "Here is the answer" | `end_turn` |

These are three separate calls. Each has its own reply, cost and stop reason. This circle is the **tool use loop**, and it is the heart of the agent in section 08.

**The full list.** Checked on 2026-12-22 against [Anthropic's guide to stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons). New ones get added, so trust the guide over this table:

| `stop_reason` | In plain English |
|---|---|
| `end_turn` | Finished |
| `max_tokens` | Hit the length limit you set |
| `stop_sequence` | Reached a stop word that you chose |
| `tool_use` | Waiting for your code to run a tool |
| `pause_turn` | Paused during a long job with tools that run on Anthropic's side. Send the reply back to continue |
| `refusal` | Declined to answer |
| `model_context_window_exceeded` | No room left: the question and answer together filled the model's limit |
| `server_timeout` (beta) | Ran out of time, with an optional feature we don't use |
| `schema_enforcement_failed` | Was told to follow a set format and never managed it |

You don't need to memorise these. The lesson is that `end_turn` is the only one that means "a finished answer" for us now. That's why the code should check for *that*, and not list the bad ones: a reason invented next year is then refused too.

**In this project.** Suppose the model is listing 20 concepts and is cut off after 12. The list looks fine, and you would never know that 8 are missing. An error is much better than a quietly incomplete map.

For now we never offer the model any tools, so `tool_use` shouldn't appear. If it did, it would be a surprise, and an error is right. In section 08 it becomes a normal reply. `call_llm` will then have to accept it, and `LLMResponse` will need a place for the tool request, because today it only holds text. The loop itself will sit *outside* `call_llm`, so each call is still saved, priced and traced.

#### 5.3 Tokens and cost

**In plain English.** The expert charges by small chunks of text, often parts of words. Reading your chunks costs one price. Writing chunks back costs a higher one.

**The technical term.** A chunk is a **token**. The response reports both counts in `usage`. Prices are quoted per *million* tokens, written **MTok**.

**Worked example.** Pretend prices: 2 dollars per million tokens in, 10 dollars per million out. Our reply used 1,200 in and 300 out:

| | Tokens | × price | = |
|---|---|---|---|
| In | 1,200 | 2 | 2,400 |
| Out | 300 | 10 | 3,000 |
| Total | | | 5,400 |
| Divide by 1,000,000 | | | **0.0054 dollars** |

Forget the last row and your bill reads 5,400 dollars. That is the most common mistake here.

**Trap: thinking is billed too.** It counts as output, and `max_tokens` covers thinking *and* answer together. If the limit is too low, thinking can use it all up before the answer begins.

**In this project.** Real prices and model names change, so they live in config, never in code. Take current values from the pricing page (section 15).

#### 5.4 Keys: who pays?

**In plain English.** The service needs to know whose account to charge. A key works like a house key: anyone holding it can get in. So it never goes in a shared file.

**The technical term.** An **API key** is a secret string. It is usually kept in an **environment variable**, a named setting that your terminal passes to the programs it starts. The one the SDK looks for is `ANTHROPIC_API_KEY`.

**Worked example.** `anthropic.Anthropic()`, with nothing in the brackets, finds the credentials by itself. No secret appears in your code.

**In this project.** You need nothing until you choose to make a real call. Then there are two routes:

- **A key in `.env`.** Create a key in the Claude Console and put it in `.env`, which git ignores. Python does not read `.env` by itself, so load it in your terminal first: `set -a; source .env; set +a`.
- **A browser sign-in.** The SDK can also use a sign-in made with Anthropic's `ant` command-line tool. It isn't installed on this machine. You would install it yourself with `curl -fsSL https://platform.claude.com/install/ant.sh | sh`, then run `ant auth login`. It needs a Claude Console account, which is separate from claude.ai. **One caution:** if Claude Code says its own `/login` is expiring or has ended, run `/login` first. Otherwise it can switch to this sign-in without asking, which sends your conversation to your Console organization and bills it.

Claude Code never reads or fills in your `.env`.

### Part B: the secretary

#### 5.5 One door for every letter

**In plain English.** If everyone in the office posts their own letters, someone will forget to make a copy. If every letter goes through the secretary, nobody can forget.

**The technical term.** A **wrapper** is your own function around someone else's, adding what every caller needs.

**Worked example.** Three stages of a program all need the expert:

```mermaid
flowchart TD
    subgraph without["Without a wrapper"]
        a1["Stage 1"]:::work --> e1["Expert"]:::input
        a2["Stage 2<br/>forgot to save"]:::bad --> e1
    end
    subgraph with["With a wrapper"]
        b1["Stage 1"]:::work --> w["<b>One wrapper</b><br/>saves, counts, limits"]:::good
        b2["Stage 2"]:::work --> w
        w --> e2["Expert"]:::input
    end
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**In this project.** Our rule is that only `llm.py` imports `anthropic`, and everything else asks through `call_llm`. If the rule is kept, every call is saved and traced.

**What enforces it?** Python itself would let any file import `anthropic`. A test, `tests/test_import_rule.py`, reads every file in `src/MindMap` and fails if any file except `llm.py` imports it. It can't stop another file from calling `anthropic_send` directly, so always go through `call_llm`.

#### 5.6 Handing the secretary a postal service

**In plain English.** The secretary doesn't own a post office. You tell them which one to use. On a real day, it's the real post. For a rehearsal, you give them a toy postbox. They do exactly the same work either way.

**The technical term.** Giving a function the thing it depends on, as an argument, is **dependency injection**. The toy version is a **fake**, one kind of **test double**.

**Worked example.** `ask` doesn't know or care who answers:

```python
def ask(question, send):
    reply = send(question)
    return reply["stop_reason"]

print(ask(letter, send=pretend_expert))
```
```text
end_turn
```

Look closely at `send=pretend_expert`. There are **no brackets** after `pretend_expert`. We are handing over the function itself, not calling it. `ask` calls it later, on the line `send(question)`.

```mermaid
flowchart TD
    real["Real run<br/>send=anthropic_send"]:::input --> wrapper["<b>call_llm</b><br/>exactly the same code"]:::work
    fake["Test<br/>send=FakeSend()"]:::input --> wrapper
    wrapper --> r1["Real run: internet, costs money"]:::bad
    wrapper --> r2["Test: no internet, free"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

(Red here means "costs money", not "wrong".)

**In this project.** This is why all 19 tests are free and need no key.

### Part C: the diary

#### 5.7 A file you only add to

**In plain English.** A diary gets a new line at the bottom each time. You never go back and rewrite yesterday.

**The technical term.** Opening a file in **append** mode, `"a"`, adds to the end. A file with one JSON object on each line is called **JSON Lines**, and its name ends in `.jsonl`.

**Worked example.** Two entries, written separately:

```python
import json
from pathlib import Path

diary = Path("diary.jsonl")

with diary.open("a") as file:
    file.write(json.dumps({"what": "bought a fern"}) + "\n")

with diary.open("a") as file:
    file.write(json.dumps({"what": "watered it"}) + "\n")

print(diary.read_text())
```
```text
{"what": "bought a fern"}
{"what": "watered it"}
```

- `json.dumps(...)` turns the dictionary into one line of text.
- `"\n"` ends the line, so the next entry starts on a new one.

One letter makes all the difference:

| Mode | What it does | After both writes |
|---|---|---|
| `"a"` (append) | Adds to the end | Both lines |
| `"w"` (write) | **Empties the file first** | Only "watered it" |

**Trap: some things can't be written as JSON.** Python objects without a text form make `json.dumps` fail:

```python
try:
    json.dumps({"pot": object()})
except TypeError as error:
    print(error)
```
```text
Object of type object is not JSON serializable
```

So turn the entry into text **first**, and open the file only once that has worked. Then a bad entry can never leave half a line behind.

**In this project.** "The diary" is just our nickname for the file `runs/<run_id>/trace.jsonl`. They are the same thing, and each run gets its own. If a run crashes halfway, everything written before the crash is still there to read.

#### 5.8 What goes in each entry

**In plain English.** A useful diary entry answers the questions you'll ask later: when, what, who decided, why, and what did it cost?

**The technical term.** The whole diary of one run is a **trace**, and each entry is an **event**. Times are written in **UTC**, the world's shared clock, so they mean the same everywhere.

**Worked example.** One event from a baking run:

| Key | Example | The question it answers |
|---|---|---|
| `timestamp` | `"2026-03-01T09:30:00+00:00"` | When? |
| `step` | `"bake"` | During which step? |
| `decided_by` | `"code"` | Who decided? |
| `decision` | `"set oven to 180"` | What was decided? |
| `reason` | `"recipe says so"` | Why? |
| `inputs` | `{"recipe": "bread"}` | Based on what? |
| `outputs` | `{"ok": true}` | What happened? |
| `cost_usd` | `0.0` | What did it cost? |

**In this project.** `decided_by` looks dull now, because the answer is always `"code"`. In section 08 some decisions will come from the agent, and this key lets you check every choice it made. That is the "no black boxes" promise at work.

### Part D: saving money

#### 5.9 Photocopies: never pay twice for the same question

**In plain English.** Before posting, the secretary checks the filing cabinet. If this exact letter was sent before, they read out the photocopied reply. It's free, and it says the same thing every time.

To find it quickly, each letter gets a **fingerprint**: a short code worked out from its contents.

**The technical term.** The fingerprint is a **hash**. We use one called SHA-256. The same text always gives the same hash, and different text gives a different one for all practical purposes. The cabinet is a **cache**, and using a saved reply is a **replay**.

**Worked example.** Let's fingerprint some shopping notes. Only the first 12 characters are shown:

```python
import hashlib

def fingerprint(note):
    text = json.dumps(note, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:12]

print(fingerprint({"plant": "fern", "pots": 2}))
print(fingerprint({"pots": 2, "plant": "fern"}))
print(fingerprint({"plant": "fern", "pots": 3}))
```
```text
e6365968acde
e6365968acde
ac0caac8b8bb
```

- Notes 1 and 2 say the same thing in a different order. Same fingerprint. Good.
- Note 3 asks for 3 pots, not 2. Completely different fingerprint. Also good.

`sort_keys=True` makes the first part work. It writes the keys in alphabetical order every time. Without it, the same note in a different order would look like a new one:

```python
print(json.dumps({"plant": "fern", "pots": 2}) == json.dumps({"pots": 2, "plant": "fern"}))
```
```text
False
```

**In this project.** The whole request is fingerprinted, and the exchange is saved as `runs/<run_id>/llm/<fingerprint>.json`. Change the model, the prompt or anything else and the fingerprint changes. You can't be given an old answer to a new question.

**Trap: "just set temperature to 0".** You may read that this makes a model repeatable. `temperature` was a randomness setting, and it is **gone**: current models reject any non-default value with an error, and our installed SDK has no such argument. Replay is what gives us repeatability instead.

**What replay does not do.** It doesn't make the *model* consistent. It repeats a *saved answer*. Start a new run with an empty cabinet, and the wording may differ.

#### 5.10 The spending limit

**In plain English.** The secretary checks the purse *before* posting, not when the bill arrives.

**The technical term.** A **guard** is a check that stops a program before it does something it must not do.

**Worked example.** The rule: refuse if what you've spent has reached the limit.

| Limit | Spent so far | Result |
|---|---|---|
| 1.00 | 0.40 | Send |
| 1.00 | 1.00 | Refuse |
| 0.00 | 0.00 | Refuse. A limit of zero means spending is off |

The last row is why the check needs "reached" (`>=`) and not "gone past" (`>`).

**In this project.** `config/MindMap.toml` ships with `max_usd = 0.0`, so nothing can be spent until you change it. Replays are free, so they are allowed even then.

**What it does not do.** It can go over by one call, because the cost is only known afterwards. `max_tokens` limits how large that last call can be. Limits on steps, pages and time come in section 08.

#### 5.11 When the post fails

**In plain English.** If the line is busy, try again. If the number is wrong, trying again won't help.

**The technical term.** Repeating a failed request is a **retry**. A named error in Python is an **exception**.

**Worked example.**

| What happened | Worth retrying? | Who handles it |
|---|---|---|
| The connection dropped | Yes | The SDK retries, twice by default |
| The request was malformed (a "400 error") | No | The SDK raises an exception at once |

**In this project.** The SDK already does this, so don't write your own retry loop. If it gives up, let the error stop the run where you can see it. In v0 we also don't switch to a second model after a refusal, because the record should show exactly which model you asked.

## 6. How the pros do it: design options

| Option | Good | Bad |
|---|---|---|
| Call the SDK directly wherever needed | Least code | Nothing guarantees a call is saved |
| **Your own small wrapper** (chosen) | You can read all of it, and fakes make tests free | You maintain it |
| A framework (LangChain and others) | Many features | Hides prompts and calls, against "no black boxes" |
| A logging or tracing service | Nice dashboards | Another account, and data leaves your machine |

Two API features have similar names to ideas here, but are different and not used yet: **prompt caching** (the service gives a discount on repeated text, while our replay avoids the call entirely) and **batches** (cheaper but slower). Look at both again once you can measure your costs.

## 7. The spec: what you will build

### `write_trace_event`

It takes `run_dir`, then by name: `step`, `decided_by`, `decision`, `reason`, `inputs`, `outputs`, and `cost_usd` (0.0 if not given). It must:

1. Add one JSON line to `run_dir/trace.jsonl`, with those keys plus `timestamp` in UTC.
2. Create the folder if it doesn't exist.
3. Write nothing at all if a value can't be saved.

### `call_llm`

This is the picture from section 3 with the real details added:

```mermaid
flowchart TD
    s1["<b>1.</b> Fingerprint<br/>the request"]:::work --> s2{"<b>2.</b> Is there a<br/>saved reply?"}:::work
    s2 -->|no| s3{"<b>3.</b> Is budget<br/>left?"}:::work
    s3 -->|no| refuse["Trace the refusal,<br/>RuntimeError"]:::bad
    s3 -->|yes| s4["<b>4.</b> Send, then save<br/>request and reply"]:::work
    s2 -->|yes| s5["<b>5.</b> Work out the cost,<br/>write the trace"]:::work
    s4 --> s5
    s5 --> s6{"<b>6.</b> Did it end with<br/>end_turn?"}:::work
    s6 -->|yes| ok["LLMResponse"]:::good
    s6 -->|no| fail["RuntimeError"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Now each step, slowly. All of them live in `llm.py`; step 5 also calls `trace.py`.

**Step 1: fingerprint the request.**
- *Input:* the request dictionary. *Output:* a 64-character string.
- *Can go wrong:* without sorted keys, one question gets two fingerprints.
- *Principle:* determinism where possible.

**Step 2: look for a saved reply.**
- *Input:* the fingerprint. *Output:* the saved reply, or nothing.
- *Can go wrong:* an unfinished answer was saved too, so asking again replays the failure. Change the request to ask afresh.
- *Principle:* everything is saved, so it can be replayed.

**Step 3: check the budget,** only if nothing was saved.
- *Input:* for example `spent_usd=0.0, max_usd=0.0`. *Output:* carry on, or a traced refusal and a `RuntimeError`.
- *Can go wrong:* doing this before step 2 would block free replays.
- *Principle:* hard budgets.

**Step 4: send and save.**
- *Input:* the request. *Output:* the reply, saved as `{"request": ..., "response": ...}`.
- *Can go wrong:* network or API errors. Let them stop the run.
- *Principle:* everything is saved.

**Step 5: work out the cost and write the trace.**
- *Input:* `usage` and the two prices. *Output:* one trace event. A replay costs 0.
- *Can go wrong:* forgetting to divide by 1,000,000.
- *Principle:* every run has a trace.

**Step 6: check it finished, and return.**
- *Input:* the reply. *Output:* an `LLMResponse`, or a `RuntimeError`.
- *Can go wrong:* reading the first block and getting thinking instead of the answer.
- *Principle:* typed boundaries.

**Why does tracing (5) come before checking (6)?** Because you paid for an unfinished answer too. If you checked first, the error would stop the function and the cost would never be written down.

### `anthropic_send`

It makes an `anthropic.Anthropic()` client, calls `client.messages.create(**request)`, and returns the result's `.to_dict()`. The `**` unpacks the dictionary into named arguments, so `{"max_tokens": 100}` becomes `max_tokens=100`. No test covers this function, because it needs the network.

### Build order

*The code is written now and passes everything. The table still shows which part of the code each group of tests depends on.*

Build one part, run the tests, and watch the number of failures fall:

```bash
.venv/bin/python -m pytest tests/test_trace.py tests/test_llm.py -q
```

| Stage | Add | Failed | Passed |
|---|---|---|---|
| Start | Nothing | 19 | 0 |
| A | `write_trace_event` | 13 | 6 |
| B | `call_llm`: send, save, cost, trace, return the text | 8 | 11 |
| C | Replay | 5 | 14 |
| D | Budget guard | 3 | 16 |
| E | Stop-reason check | 0 | 19 |

## 8. Predict first (optional)

*Answers are in section 16.*

1. You run the same request twice. How many calls, how many trace lines, and what does the second one cost?
2. `max_usd` is 0, but the reply is already saved. Error or answer?
3. You change only the system prompt. Replay or new call?

## 9. Optional exercises

*Optional. Skip freely. Reading, your own notes, questions in chat and building are the main path.*

#### Exercise 1: keep a plant diary
- **Practises:** 5.7.
- **Time and tools:** 10 minutes, Python.
- **Goal:** add two events and read them back.
- **Worked example first:** the fern diary in 5.7.
- **Your task:** 1. Append `{"what": "watered", "plant": "fern"}` to `plants.jsonl`. 2. Append the same for `"basil"`. 3. Print a list of the plant names.
- **What "done" looks like:** `['fern', 'basil']`. Run it again and the list doubles.
- **Stuck?** Rung 1: which file mode adds to the end? Rung 2: read one line at a time, not the whole file at once.

#### Exercise 2: price a letter
- **Practises:** 5.3.
- **Time and tools:** 5 minutes, paper.
- **Goal:** work out a cost by hand.
- **Worked example first:** the table in 5.3.
- **Your task:** pretend prices are 3 in and 15 out per million. The call used 2,000 in and 400 out.
- **What "done" looks like:** one number, in dollars.
- **Stuck?** Rung 1: do two separate multiplications. Rung 2: what must you divide by?

## 10. Apply to the MindMap

1. Read `src/MindMap/trace.py` with [walkthrough 05](../../walkthroughs/05-trace/0-overview.md).
2. Read `src/MindMap/llm.py` with [walkthrough 06](../../walkthroughs/06-llm/0-overview.md), one step at a time.
3. Run the practice example in part 3 of that walkthrough. It needs no key.
4. Read [walkthrough 07](../../walkthroughs/07-llm-tests/0-overview.md), so you know what each test protects.
5. Optional real call: choose a model, fill in current prices, set a small budget, then say "run". Compare the saved reply with the shape of the pretend one.
6. Answer the explain-back questions in both walkthroughs, and ask about anything that isn't clear.

## 11. Hint ladder (rungs 1 and 2)

| Symptom | Rung 1: ask yourself | Rung 2: look at |
|---|---|---|
| The trace has only one line | How is the file opened? | The mode table in 5.7 |
| The key-order test fails | Are two equal dictionaries always written the same way? | `sort_keys` in 5.9 |
| The cost is huge | What unit is the price in? | The last table row in 5.3 |
| `KeyError: 'text'` | Are all the sheets alike? | Trap 1 in 5.2 |
| The budget test fails on a replay | Which comes first, looking or checking? | Steps 2 and 3 in section 7 |

## 12. Pitfalls

- Saving only successful answers. The failures are the ones you'll most need to read.
- Putting a model name or price in code.
- Committing `.env` or `runs/`.
- Assuming the pretend reply will always match the real API. Your first real call is the check.

## 13. Explain-back checklist

- [ ] I can name the parts of a request and a response.
- [ ] I can work out a call's cost.
- [ ] I can say why there is only one `call_llm`.
- [ ] I can say what replay does and does not guarantee.
- [ ] I can say why the trace is only ever added to.
- [ ] I can walk through the six steps in order, using the secretary.

## 14. Cheat sheet and glossary

| I want to... | Use |
|---|---|
| Turn a dictionary into one line of text | `json.dumps(d)` |
| Always write keys in the same order | `json.dumps(d, sort_keys=True)` |
| Turn text back into a dictionary | `json.loads(text)` |
| Add to the end of a file | `path.open("a")` |
| Fingerprint some text | `hashlib.sha256(text.encode()).hexdigest()` |
| Pass a function to another function | `send=my_function`, with no brackets |
| Turn a dictionary into named arguments | `f(**d)` |

| Term | Meaning |
|---|---|
| API | A fixed way for programs to ask each other for things |
| SDK | A library that sends the requests for you |
| Token | A small chunk of text, the unit you pay for |
| Content block | One labelled part of a reply |
| Stop reason | Why the reply ended |
| Turn | One side's go in the conversation |
| Tool use | The model pausing to ask your code to run a function |
| Wrapper | Your function around a library call |
| Dependency injection | Handing a function the thing it relies on |
| Fake | A pretend version used in tests |
| JSON Lines | One JSON object per line |
| Hash | A short fingerprint of some text |
| Cache, replay | Saved replies, and reusing one |
| Guard | A check that blocks a forbidden action |

## 15. Further reading

- Messages API: https://platform.claude.com/docs/en/api/messages
- Stop reasons, the full list: https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons
- Tool use: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- Python SDK: https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python
- Models and pricing: https://platform.claude.com/docs/en/models/overview
- Thinking: https://platform.claude.com/docs/en/build-with-claude/thinking
- Removed parameters: https://platform.claude.com/docs/en/about-claude/model-deprecations
- Python `json`: https://docs.python.org/3/library/json.html
- Python `hashlib`: https://docs.python.org/3/library/hashlib.html

## 16. Answer key

**Predict first.**
1. One call and two trace lines. The second costs 0.
2. You get the answer, because a replay is free.
3. A new call. The request changed, so its fingerprint did too.

**Exercise 1.**

```python
plants = Path("plants.jsonl")
for plant in ["fern", "basil"]:
    with plants.open("a") as file:
        file.write(json.dumps({"what": "watered", "plant": plant}) + "\n")
print([json.loads(line)["plant"] for line in plants.read_text().splitlines()])
```
```text
['fern', 'basil']
```

**Exercise 2.** (2000 × 3 + 400 × 15) / 1,000,000 = 0.012 dollars.
