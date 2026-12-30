# Walkthrough 01: project setup

*Before this: [Lecture 00, Orientation, the whole system](../../lectures/00-orientation/0-overview.md) · After this: [Walkthrough 02, agent guardrails](../02-agent-guardrails/0-overview.md) · [Reading guide](../../README.md)*

Covers `pyproject.toml`, `.gitignore`, `.env.example`, `config/MindMap.toml` and the stubs in `src/MindMap/`. Matches the files as they exist on 2026-12-30.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is an error or a stop.

## 1. Purpose and big picture

### The whole idea in one minute

Before a new kitchen cooks anything, someone sets it up. They write a **shopping list** of equipment. They stick a **house-rules sheet** on the wall. They keep the **safe key** out of sight. They put a sign on what must **never go in the photo album**. And they put **labels on empty shelves**, so everyone knows what will go where.

None of that is cooking. But without it, nobody can start.

```mermaid
flowchart TD
    list["<b>pyproject.toml</b><br/>what to install"]:::input --> kitchen["A folder where<br/>code can run"]:::work
    rules["<b>config/MindMap.toml</b><br/>settings and limits"]:::input --> kitchen
    key["<b>.env</b><br/>your secret keys"]:::bad --> kitchen
    shelves["<b>Stubs</b><br/>labelled, empty"]:::input --> kitchen
    kitchen --> ready["Ready to build"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

(`.env` is red because it must never be shared.)

| In the kitchen | In the repo |
|---|---|
| The shopping list | `pyproject.toml` |
| The house rules on the wall | `config/MindMap.toml` |
| The safe key | `.env`, which only you create |
| A picture of what the key looks like | `.env.example` |
| "Never photograph these" | `.gitignore` |
| Labels on empty shelves | The stubs |

Nothing here does any research. It only makes the later work possible.

## 2. Block by block

### First, how to read a TOML file

Two of these files are written in **TOML**, a simple format for settings. It has three parts:

| You see | It means |
|---|---|
| `[budget]` | A heading. Everything below belongs to it |
| `max_steps = 30` | A setting and its value |
| `# some words` | A note for people. The computer ignores it |

Square brackets *after* an equals sign are different: `testpaths = ["tests"]` is a list.

### Group 1: `pyproject.toml`

*Question: what is this project, and what does it need?*

**Name and version**

```toml
[project]
name = "mindmap"
version = "0.0.1"
description = "MindMapper: agents research a topic and build a sourced, ring-structured concept map."
requires-python = ">=3.12"
```

- `name` is what installers call it: `mindmap`, in lower case. In Python code you write `import MindMap`. They are two different names for the same project.
- `requires-python = ">=3.12"` means 3.12 or newer. We need it because `networkx` 3.7 does.
- **Why this way.** The rejected alternative is allowing Python 3.10. Installing would then fail on `networkx`, with a more confusing message.

**What the app needs**

```toml
# Lower bounds are the current stable releases checked on PyPI on 2026-11-22.
dependencies = [
    "pydantic>=2.14",
    "httpx>=0.28",
    "trafilatura>=2.3",
    "networkx>=3.7",
    "pyvis>=0.3.2",
    "anthropic>=2.12",
]
```

| Library | Its job | Section |
|---|---|---|
| `pydantic` | Checks the shape of data | 01 |
| `anthropic` | Talks to the language model | 02 |
| `httpx` | Downloads pages | 03 |
| `trafilatura` | Turns a messy page into clean text | 03 |
| `networkx` | Stores and studies the graph | 06 |
| `pyvis` | Draws the interactive map | 07 |

`>=` means "this version or newer".

- **Why this way.** The rejected alternative is `==`, which demands one exact version. That belongs in a **lockfile**, a separate record of exactly what was installed.
- **Trap.** There is no lockfile here yet. So installing again next month could give you newer versions.

**What only you need**

```toml
[dependency-groups]
dev = [
    "pytest>=9.2",
    "ruff>=0.17",
]
```

`pytest` runs the tests. `ruff` checks the code's style and finds common mistakes. The finished app needs neither, so they're listed apart.

- **Why this way.** The rejected alternative is putting them in the main list. Then anyone who only uses the app would have to install them too.

**The command, and how to build it**

```toml
[project.scripts]
MindMap = "MindMap.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/MindMap"]
```

- `MindMap = "MindMap.cli:main"` creates a command. Typing `MindMap` runs the `main` function in `cli.py`.
- `hatchling` is the tool that packs the project up for installing.
- `packages` says which folder is the real code.
- **Why this way.** The rejected alternative is an older build tool that needs more configuration.
- **Trap.** The command exists already, but `main` is still a stub. Running it gives `NotImplementedError`.

**Settings for the two tools**

```toml
[tool.pytest.ini_options]
# Lets `pytest` import MindMap straight from src/ without installing the package.
pythonpath = ["src"]
testpaths = ["tests"]
# pytest looks at every item in this folder. The file with the real keys is none of its business.
addopts = "--ignore=.env"

[tool.ruff]
line-length = 100
src = ["src", "tests"]
```

- `testpaths` tells pytest where the tests are.
- `addopts` adds something to every test command. Here it says: skip `.env`. pytest looks at everything in the project folder, and it stopped with an error when Claude ran it, because Claude isn't allowed to touch that file. The tests don't need your keys.
- `pythonpath` tells pytest where to find our code, even if the project isn't installed.
- `line-length` lets lines run to 100 characters.
- **Trap: this line isn't doing any work right now.** The project *is* installed in `.venv`, so Python finds `MindMap` anyway. I removed `pythonpath` in a scratch copy and all 37 schema tests (the number at that time) still passed. It matters on a machine where the project hasn't been installed.

### Group 2: `.gitignore`

*Question: what must never be saved in the project's history?*

Git keeps a history of every file you give it. That history is hard to erase, so some things should never go in.

**Secrets**

```gitignore
# secrets
.env
.env.*
!.env.example
```

| Line | Meaning |
|---|---|
| `.env` | Ignore this file |
| `.env.*` | Ignore anything starting with `.env.` |
| `!.env.example` | ...except this one. `!` means "but keep" |

**Trap.** Ignoring a file only helps *before* it's saved. If a key gets into the history, ignoring it later doesn't remove it. You'd have to cancel the key.

**Things that can be made again**

```gitignore
# environments and caches
.venv/
venv/
__pycache__/
*.pyc
.pytest_cache/
.ruff_cache/
*.egg-info/
dist/
```

These are installed libraries and temporary files. Any computer can rebuild them, so saving them only wastes space.

**The results of runs**

```gitignore
# run output (can be large, may hold fetched pages)
runs/*
!runs/.gitkeep
```

- Runs can be large, and may hold copies of other people's web pages.
- Git doesn't save empty folders. The empty file `.gitkeep` is there so that `runs/` still exists.
- **Trap.** It has to be `runs/*`, not `runs/`. If the whole folder is ignored, git won't look inside it, and the "but keep" line does nothing.

**Personal bits**

```gitignore
# local Claude Code overrides
.claude/settings.local.json
CLAUDE.local.md

.DS_Store

# editor settings
.vscode/
```

Your own Claude Code settings, a file that macOS creates by itself, and the settings of your editor, VS Code. They're about how *you* work, not about the project.

### Group 3: `.env.example`

*Question: which secrets will the app need?*

```text
# Copy to .env and fill in yourself. Claude Code never reads or fills the real .env.
ANTHROPIC_API_KEY=
# Chosen in section 03 (search API lecture):
SEARCH_API_KEY=
```

It lists the *names* of the keys with nothing filled in. You copy it to `.env` and add the real values yourself.

- **Why this way.** The rejected alternative is writing keys in the code. Anyone who sees the code would then have your keys, and could spend your money.
- **Trap.** Nothing reads `.env` automatically. Something has to load it.

### Group 4: `config/MindMap.toml`

*Question: which choices might you want to change without touching code?*

**The model**

```toml
# Central config, read by src/MindMap/config.py. Prices and rules change: check the current docs.

# Which model does which job. Each name must be one of the models below.
[tasks]
extract = "claude-sonnet-5-6"

# Prices are in dollars per million tokens, from
# https://platform.claude.com/docs/en/about-claude/pricing . max_tokens is the longest answer
# that we pay for. The model's thinking counts too.
[models."claude-haiku-5-5"]
input_usd_per_mtok = 0.10
output_usd_per_mtok = 0.50
prices_checked = 2026-12-30
max_tokens = 16000
# Longer questions cost five times as much, so we don't send them.
max_input_tokens = 100000

[models."claude-sonnet-5-6"]
input_usd_per_mtok = 2.0
output_usd_per_mtok = 10.0
prices_checked = 2026-12-30
max_tokens = 16000

[models."claude-opus-5-6"]
input_usd_per_mtok = 4.0
output_usd_per_mtok = 20.0
prices_checked = 2026-12-30
max_tokens = 16000
```

This is the only place where models are named: which job uses which one, and what each costs. The prices and the other new settings are explained in [the first-page walkthrough](../18-first-page/1-the-settings.md).

**The limits**

```toml
[budget]
# Hard limits per run. Set max_usd to 0.0 to turn all spending off.
max_steps = 30
max_pages = 40
max_usd = 1.0
max_seconds = 600
```

| Setting | Stops the run when |
|---|---|
| `max_steps` | The agent has taken 30 steps |
| `max_pages` | It has downloaded 40 pages |
| `max_usd` | It would spend more than 1 dollar |
| `max_seconds` | Ten minutes have passed |

- 30, 40 and 600 are starting guesses, not recommendations.
- **Trap: a number in a file stops nothing by itself.** Code has to read it and obey it. `max_usd` is obeyed since 2026-12-30. The other three wait for section 08.

**The layout of the map**

```toml
# How the map is laid out (section 06). Scores run from 0 to 1.
[map]
# How much pages count for the score. Links count for the rest.
pages_weight = 0.7
# The lowest score for the core, for the inner ring, and for being on the map at all.
core_from = 0.6
inner_from = 0.3
shown_from = 0.1
# The most that a ring can hold. What doesn't fit moves one ring outward.
max_core = 7
max_inner = 18
max_outer = 20
# People are always in the outer ring, and are counted separately.
max_people = 10
```

These decide which ideas go in the middle, and how many fit in each ring. They're explained in [lecture 06](../../lectures/06-graph-and-rings/3-from-scores-to-rings.md).

**Good manners**

```toml
[politeness]
# Tells websites who we are and where to find us. No personal details.
user_agent = "MindMapper/0.0.1 (https://github.com/jiffylesica/MindMapper)"
seconds_between_requests = 2.0
seconds_before_search = 5.0
```

Say who we are, and wait between requests: two seconds for pages, and five before a search. We also always obey `robots.txt`, the file where a website says what automated visitors may do. That isn't a setting, because it shouldn't be possible to turn it off.

**Trust tiers**

```toml
# Trust tiers: 1 = most trusted. Suggested starting order from the brief.
[trust_tiers]
1 = "official reference, standards, government, university"
2 = "Wikipedia and Wikidata"
3 = "professional-society glossaries and explainers"
4 = "textbook chapters and lecture notes"
5 = "general web articles"
6 = "scholarly databases (e.g. OpenAlex): people and landmark works"
7 = "topic datasets (Kaggle, Hugging Face)"
```

These are the seven levels from lecture 00. The schema refuses any other number.

**Trap.** When Python reads this file, the names on the left arrive as *text*. You get `"1"`, not `1`:

```python
import tomllib

settings = tomllib.loads('[trust_tiers]\n1 = "official"')
print(settings)
```
```text
{'trust_tiers': {'1': 'official'}}
```

**The guest list**

```toml
# The ONLY sites the app may contact, and how far we trust each. Add entries deliberately.
[sites."en.wikipedia.org"]
trust_tier = 2
source_type = "reference"

[sites."www.wikidata.org"]
trust_tier = 2
source_type = "reference"
```

These are the only sites the app may contact, and how far we trust each. Adding one here widens what it can reach, so do it on purpose.

- **Why this way, for the whole file.** The rejected alternative is scattering these values through the code. They'd be hard to find and hard to review.

### Group 5: the stubs

*Question: where will each piece go?*

A **stub** is a function with a name, inputs and a description, but no working code. Here is one:

```python
def plain_english(definitions: list) -> str:
    """Write a newcomer explanation using ONLY sourced definitions; drop anything unsourced."""
    raise NotImplementedError
```

| Piece | Meaning |
|---|---|
| `definitions: list` | The input is a list |
| `-> str` | It gives back text |
| The text in `"""` | What it must do |
| `raise NotImplementedError` | "Nobody has written this yet" |

All the others follow the same pattern:

| Folder | Stubs |
|---|---|
| `pipeline/` | `explain.py` |
| `agent/` | `budget.py`, `loop.py` |
| `src/MindMap/` | `cli.py` |

`schema.py`, `trace.py`, `llm.py`, and `web.py`, `search.py`, `fetch.py`, `read.py` and `extract.py` in `tools/`, and `verify.py`, `merge.py`, `graph.py` and `rank.py` in `pipeline/`, are no longer stubs. They have their own walkthroughs.

The empty `__init__.py` files tell Python that a folder contains code it can import.

- **Why this way.** The rejected alternative is empty files. A stub fails *loudly* and names the missing piece. An empty file would only say that the function can't be found.
- **Trap.** `graph.py` imports `networkx` at the top. If it isn't installed, it fails as soon as you import it, before you call anything.

### What this setup does *not* do

- It doesn't enforce the budgets or the guest list. Your code will.
- It doesn't record exact library versions. There's no lockfile yet.
- It doesn't start a git history.

## 3. Run it yourself

```bash
.venv/bin/python -m pytest -q
```

```bash
.venv/bin/MindMap
```

Predict first (optional):

1. Do any tests fail?
2. What does the second command end with?

Answers:

1. None. On 2026-12-22, all 57 passed. (Before `trace.py` and `llm.py` were written, 19 failed, and that was fine: those tests were waiting for them.) Since 2026-12-27 there are also 34 tests for section 03. They all pass too. So do the 19 tests for section 04, so expect 110 passed.
2. `NotImplementedError`, because `main` is a stub.

## 4. Experiment (optional)

Put each change back afterwards.

1. Remove the `pythonpath` line and run the schema tests. Do they fail?
2. Set `max_steps = 1`. What changes when you run the tests?

Answers:

1. No, all 38 pass, because the project is installed in `.venv`.
2. Nothing. No code reads the limit yet.

## 5. Explain-back checklist

- [ ] I can say what each of the four files is for.
- [ ] I can explain the difference between `>=` and `==`, and what a lockfile adds.
- [ ] I can say why `max_usd = 0.0` matters, and why it isn't enough by itself.
- [ ] I can explain what `!` does in `.gitignore`.
- [ ] I can explain why a stub is better than an empty file.

Docs: [writing `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) · [TOML](https://toml.io/en/) · [gitignore](https://git-scm.com/docs/gitignore) · [pytest configuration](https://docs.pytest.org/en/stable/reference/customize.html)
