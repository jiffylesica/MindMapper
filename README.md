# MindMapper

You type a topic; a small set of agents researches it and produces a **sourced graph map** of the field (core concepts in the middle, themes and methods around them, people and landmark reading on the outside). Every claim links to a source; unsupported claims are dropped. Build topic: **AI in energy**. Lectures and toy examples use simple everyday things (bicycles, kitchens, libraries), in plain English.

This is not a course. You **build the product yourself** and learn each concept from a lecture written just before you need it. Claude Code is your **lecturer and code reviewer**, not the builder. Goal: you can explain every file, prompt, agent decision and number ("no black boxes").

## How you and Claude Code work together

| You | Claude Code |
|---|---|
| Write the MindMap code (`src/MindMap/`) | Writes lectures, tests, fixtures, stubs, config, walkthroughs |
| Say "write X" when you want code written for you | Writes X, **with a walkthrough**, for that piece only |
| Predict before running; explain back | Asks you to predict; reviews your code (doesn't rewrite it) |
| Approve changes to guardrail files | Asks before touching `AGENT_GUIDELINES.md`, `.claude/settings.json`, `.gitignore` |

When you're stuck, Claude uses a **hint ladder**: guiding question, nudge, pointer to docs, then (only after you've tried) a snippet of 10 lines or fewer on toy data. A clear "write `fetch.py`" skips the ladder.

## Your routine

### First time using Claude Code?
Do **`docs/lectures/cc/CC00-getting-started.md`** first. It explains, from zero, how to start a session, read permission prompts, stop and undo, and use the everyday commands, in either the desktop app or the terminal.

### Starting a session
1. **Desktop app:** open the **Code** tab, click **+ New**, choose **Local**, and choose the folder `~/Dev/MindMapper` (the repo root). **Terminal:** run the commands below. This needs the separate command-line version of Claude Code: if you see `command not found: claude`, either keep using the desktop app or install it yourself from the [official quickstart](https://code.claude.com/docs/en/quickstart). Either way, Claude Code reads `CLAUDE.md` automatically.

```bash
cd ~/Dev/MindMapper
claude
```

2. Say: **"start session"** (or anything similar). `CLAUDE.md` tells Claude to read `AGENT_GUIDELINES.md`, `PROGRESS.md` and the tail of `DECISIONS.md`, confirm where you are, and ask what you want to do today.
3. Pick one task: "next lecture", "I'm working on lecture 01, here's my code", "write X", or a Claude Code craft lesson.

### Working through a section
1. Read `docs/lectures/NN-name.md` (it ends with an explain-back checklist).
2. The "predict first" questions and the exercises are optional; take your own notes and ask follow-up questions in chat instead if you prefer.
3. Write the code. Run the section's tests (see below). Predicting the result first is optional.
4. Show Claude your code for review. Ask for a hint if stuck.
5. Read the matching `docs/walkthroughs/` file for any code Claude wrote.
6. Tick the explain-back items in `PROGRESS.md` only when you can answer them aloud.
7. Say "next lecture" to get the next one (lectures are written just in time).

### Ending a session
Ask Claude to wrap up. It updates `PROGRESS.md` (and `DECISIONS.md` if a real decision was made) and tells you in one line what it changed. Then `/clear` or just close the session; the next session recovers everything from those files, not from chat memory.

### Handy Claude Code commands (see CC01/CC02 for details)
- `/context`: what's using the context window; `/clear`: fresh session; `/compact`: summarise history; `/rewind`: roll back; `/memory`: see which instruction files are loaded; `/sandbox`: view or change the sandbox.
- Keep one task per session; put anything that must survive in a file.

## One-time setup (not done yet)
Nothing is installed. The project needs **Python 3.12 or newer** (networkx 3.7 requires it) and the dependencies in `pyproject.toml`. `uv` was not found on your machine, so choose how you want to set up the environment. Claude will not install anything globally; ask first if you want it to create the venv or add a dependency.

Once you have `uv` (installed by you, from its official docs), the usual flow is:

```bash
uv sync
```

Then run tests from the repo root:

```bash
uv run pytest
```

Until then, a plain `python3 -m pytest` works for the schema tests if `pydantic` and `pytest` are installed. Optional: copy `.env.example` to `.env` and fill in keys **yourself**; Claude never reads or fills `.env`.

**Section 01 right now:** `tests/test_schema.py` fails with an ImportError until you write `src/MindMap/schema.py`. That is intended.

## Safety and containment
- Rules: `AGENT_GUIDELINES.md` (repo-only work, no secrets, no spending, no global installs). It includes a table of what is enforced by tooling and what is only advisory.
- Enforcement: `.claude/settings.json` has permission rules (allow / ask / deny) and a sandbox setting. The strongest option is a dev container with only this repo mounted; ask for a Dockerfile if you want one.
- The app itself writes only under `runs/`, reads only the sites in `config/MindMap.toml`, honours robots.txt, and stops at its budgets. `max_usd = 0.0` means no paid calls until you change it deliberately.

## Repository structure

```
MindMapper/
├── README.md                  # this file
├── BOOTSTRAP.md               # the original brief (reference; don't edit)
├── CLAUDE.md                  # teaching contract: loaded by Claude Code every session
├── AGENT_GUIDELINES.md        # containment rules, enforced vs advisory
├── PLAN.md                    # glass-box principles, section roadmap, cut list
├── PROGRESS.md                # checklists + session log (durable memory between sessions)
├── DECISIONS.md               # dated decision log
├── .claude/settings.json      # enforced permission + sandbox rules
├── .env.example               # placeholder key names; your real .env stays local and gitignored
├── .gitignore
├── pyproject.toml             # dependencies, pytest and ruff config
├── config/MindMap.toml        # model name, budgets, politeness, trust tiers, allowed sites
├── docs/
│   ├── lecture-standard.md       # the quality bar every lecture must meet
│   ├── lectures/                 # one lecture per section (00, 01 written so far)
│   │   └── cc/                   # Claude Code lessons (CC00 getting started, CC01, CC02 so far)
│   └── walkthroughs/             # step-by-step explanations of every file Claude wrote
├── src/MindMap/
│   ├── schema.py              # section 01: YOU write the models
│   ├── trace.py               # section 02
│   ├── cli.py                 # `MindMap run "<topic>"`
│   ├── tools/                 # search.py fetch.py read.py extract.py   (§03–04)
│   ├── pipeline/              # verify.py merge.py graph.py rank.py explain.py   (§05–06)
│   └── agent/                 # loop.py budget.py   (§08)
├── tests/                     # acceptance tests (red until you implement)
├── fixtures/toy/              # toy JSON data (bicycle theme) for tests and examples
├── eval/                      # answer key (§09); keep its sources away from the tool
└── runs/                      # one folder per run (gitignored)
```
Everything under `src/MindMap/` except what you've written is currently a **stub**: signatures and docstrings, body `raise NotImplementedError`.

## What gets saved where
- **Between sessions:** `PROGRESS.md` (where you are), `DECISIONS.md` (why), lectures, walkthroughs. Chat history is not memory.
- **Per app run** (once built): `runs/<run_id>/` holds every fetched page (raw and cleaned), every LLM request and response, every tool call, plus `trace.jsonl` (append-only log of each decision, its reason, inputs, outputs and cost), `graph.json` and `MindMap.html`. Nothing important lives only in memory.

## Roadmap
| # | Section | Status |
|---|---|---|
| 00 | Orientation: the whole system | lecture written |
| 01 | Ontology schema | lecture + failing tests written |
| 02 | LLM client and trace | not started |
| 03 | Search, fetch, read | not started |
| 04 | Extraction | not started |
| 05 | Verify and merge | not started |
| 06 | Graph, ranking, rings | not started |
| 07 | Viewer | not started |
| 08 | Agent loop (first end-to-end run) | not started |
| 09 | Answer key and scorecard | not started |
| 10 | Agent vs pipeline | not started |

The Claude Code craft track (CC01 to CC15) runs alongside; see `PLAN.md`. Anything not in `PLAN.md` gets flagged before Claude does it.

## Definition of done for v0
`MindMap run "AI in energy"` produces `graph.json`, `MindMap.html` and `trace.jsonl`; you can explain every file and every decision in one trace; every claim has a source URL and an excerpt that verifiably appears in the saved page; budgets are demonstrated; the scorecard exists and you know what each number means. Full list: `BOOTSTRAP.md` §8.
