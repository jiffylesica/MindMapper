# MindMapper

You type a topic; a small set of agents researches it and produces a **sourced graph map** of the field (core concepts in the middle, themes and methods around them, people and landmark reading on the outside). Every claim links to a source; unsupported claims are dropped. Build topic: **AI in energy**. Lectures and toy examples use simple everyday things (bicycles, kitchens, libraries), in plain English.

Claude Code is the **primary developer and your lecturer**. You direct the work and make the design decisions, and you learn each concept from a lecture and a walkthrough of the real code. Goal: you can explain every file, prompt, agent decision and number ("no black boxes").

## How you and Claude Code work together

| You | Claude Code |
|---|---|
| Do what costs money, needs your password or key, publishes, or installs something | Runs every other command itself |
| Choose what to work on | Writes the lecture, tests, code and walkthroughs for that section |
| Make the design decisions | Explains the options, recommends one, and asks before building on it |
| Read, ask questions, explain back | Answers, and improves the documents where they were unclear |
| Say so when you want to write a piece yourself | Leaves it to you, gives hints, and reviews your code (doesn't rewrite it) |
| Approve changes to guardrail files | Asks before touching `AGENT_GUIDELINES.md`, `.claude/settings.json`, `.gitignore` |

If you write a piece yourself and get stuck, Claude uses a **hint ladder**: guiding question, nudge, pointer to docs, then a snippet of 10 lines or fewer on toy data.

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
3. Pick one task: "next section", a question about something you read, or a Claude Code craft lesson.

### Working through a section
1. Open the reading guide, [`docs/README.md`](docs/README.md). It lists every lecture and walkthrough in reading order. Read the lecture of the section.
2. The "predict first" questions and the exercises are optional; take your own notes and ask follow-up questions in chat instead if you prefer.
3. Settle the design decisions Claude asks about.
4. Run the section's tests (see below). Predicting the result first is optional.
5. Read the walkthroughs that follow the lecture in the reading guide.
6. Tell Claude what you have read, or tick it in `PROGRESS.md`.
7. Say "next section" to go on (lectures are written just in time).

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

## Safety and containment
- Rules: `AGENT_GUIDELINES.md` (repo-only work, no secrets, no spending, no global installs). It includes a table of what is enforced by tooling and what is only advisory.
- Enforcement: `.claude/settings.json` has permission rules (allow / ask / deny) and a sandbox setting. The strongest option is a dev container with only this repo mounted; ask for a Dockerfile if you want one.
- The app itself writes only under `runs/`, reads only the sites in `config/MindMap.toml`, honours robots.txt, and stops at its budgets. `max_usd` is the spending limit in dollars; `0.0` turns paid calls off.

## Repository structure

```
MindMapper/
├── README.md                  # this file
├── BOOTSTRAP.md               # the original brief (reference; don't edit)
├── CLAUDE.md                  # teaching contract: loaded by Claude Code every session
├── AGENT_GUIDELINES.md        # containment rules, enforced vs advisory
├── PLAN.md                    # glass-box principles, section roadmap, cut list
├── PROGRESS.md                # where we are and what's next (start here)
├── SESSION_LOG.md             # what happened in each session
├── DECISIONS.md               # dated decision log
├── .claude/settings.json      # enforced permission + sandbox rules
├── .env.example               # placeholder key names; your real .env stays local and gitignored
├── .gitignore
├── pyproject.toml             # dependencies, pytest and ruff config
├── config/MindMap.toml        # model name, budgets, politeness, trust tiers, allowed sites
├── docs/
│   ├── README.md                 # the reading guide: what to read, in which order
│   ├── lecture-standard.md       # the quality bar every lecture must meet
│   ├── lectures/                 # one lecture per section (00 to 06 written so far)
│   │   └── cc/                   # Claude Code lessons (CC00 getting started, CC01, CC02 so far)
│   └── walkthroughs/             # step-by-step explanations of every file Claude wrote
├── src/MindMap/
│   ├── schema.py              # section 01: the models
│   ├── trace.py               # section 02
│   ├── config.py              # reads and checks config/MindMap.toml
│   ├── one_page.py            # tries the tools on one real page (walkthrough 18)
│   ├── cli.py                 # `MindMap run "<topic>"`
│   ├── tools/                 # search.py fetch.py read.py extract.py   (§03–04)
│   ├── pipeline/              # verify.py merge.py graph.py rank.py explain.py   (§05–06)
│   └── agent/                 # loop.py budget.py   (§08)
├── tests/                     # acceptance tests
├── fixtures/toy/              # toy JSON data (bicycle theme) for tests and examples
├── eval/                      # answer key (§09); keep its sources away from the tool
└── runs/                      # one folder per run (gitignored)
```
Sections 01 to 06 are written. `cli.py`, `explain.py` and the files in `agent/` are still **stubs**: signatures and docstrings, body `raise NotImplementedError`.

## What gets saved where
- **Between sessions:** `PROGRESS.md` (where you are), `DECISIONS.md` (why), lectures, walkthroughs. Chat history is not memory.
- **Per app run** (once built): `runs/<run_id>/` holds every fetched page (raw and cleaned), every LLM request and response, every tool call, plus `trace.jsonl` (append-only log of each decision, its reason, inputs, outputs and cost), `graph.json` and `MindMap.html`. Nothing important lives only in memory.

## Roadmap
| # | Section | Status |
|---|---|---|
| 00 | Orientation: the whole system | lecture written |
| 01 | Ontology schema | code written |
| 02 | LLM client and trace | code written, first real call made |
| 03 | Search, fetch, read | code written, first page fetched |
| 04 | Extraction | code written, tried on one page |
| 05 | Verify and merge | code written |
| 06 | Graph, ranking, rings | code written, waiting for several real pages |
| 07 | Viewer | not started |
| 08 | Agent loop (first end-to-end run) | not started |
| 09 | Answer key and scorecard | not started |
| 10 | Agent vs pipeline | not started |

The Claude Code craft track (CC01 to CC15) runs alongside; see `PLAN.md`. Anything not in `PLAN.md` gets flagged before Claude does it.

## Definition of done for v0
`MindMap run "AI in energy"` produces `graph.json`, `MindMap.html` and `trace.jsonl`; you can explain every file and every decision in one trace; every claim has a source URL and an excerpt that verifiably appears in the saved page; budgets are demonstrated; the scorecard exists and you know what each number means. Full list: `BOOTSTRAP.md` §8.
