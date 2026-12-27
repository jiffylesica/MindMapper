# MindMapper: Bootstrap Brief for Claude Code

> **How to use this file:** Put it in an empty project folder, start Claude Code there, and say:
> *"Read BOOTSTRAP.md and carry out the First Session section."*
> Claude Code should then create the repo skeleton, write the first lectures, and stop to talk with me.

---

## 1. Who I am and what I want

I'm Jiffy, an early-career software engineer (Python, Pandas, Docker, Kubernetes, REST APIs, basic PyTorch, used LangGraph once). I'm building a project called the **MindMapper**. I don't want a course. I want to **build the product** and learn every relevant concept as I go, from lecture documents I can read and write code from.

**The core promise of this repo: no black boxes.** At the end I must be able to explain every file, every prompt, every agent decision, and every number the app produces. If I can't, the section isn't done.

### The product (basic version, "v0")

A user types a **topic**. A small ecosystem of agents spins up, researches the topic across the web, and produces a **graph-based ontology** (a map of the field: concepts, definitions, how they relate, key people, where to learn more) that a newcomer can explore. Every claim links to a source. Unsupported claims are dropped.

The map is arranged in rings: **core** concepts in the middle, **inner** themes and methods around them, **outer** people, landmark works and "start here" reading. Where experts define a term differently, the map keeps all definitions side by side with attribution and marks the concept **contested**.

Build topic: **AI in energy** (grids, renewables, batteries, electrification). Practice topic for toy examples: **rowing**. Stress-test topic (later): **semiotics**.

### Design essentials (fixed for v0; changes get a dated entry in DECISIONS.md)

**Ontology structure (finalized and frozen in section 01):**

| Type | Fields |
|---|---|
| Concept | name, other names, ring (core / inner / outer), importance score |
| Definition | text, source, who said it, when, trust tier |
| Plain-English version | short newcomer explanation, plus a readability score |
| Person | name, why they matter, sources |
| Source | title, URL, date, trust tier, type (reference, glossary, article, paper, dataset) |
| Field summary | the "field in a nutshell" paragraph, written last from the core concepts |

Links between concepts are limited to four types: **is a kind of**, **is part of**, **is used for**, **is related to**. When definitions from different sources differ meaningfully, keep all of them and mark the concept **contested**. **Rule: no claim without a source.**

**The researcher's seven steps** (the pipeline and agent tools implement these): 1 Plan (topic → searches) · 2 Gather (searches → pages/records) · 3 Read (raw page → clean text with URL, date, trust tier) · 4 Pull out (text → candidate concepts, definitions, people, links) · 5 Merge (dedupe names, keep all definitions, flag disagreements) · 6 Rank (importance from source count and connectivity; important concepts go toward the center) · 7 Explain (plain-English versions, dropping anything unsourced).

**Trust tiers, most to least trusted (suggested):** official reference/standards/government/university sites → Wikipedia and Wikidata → professional-society glossaries and explainers → textbook chapters and lecture notes → general web articles → scholarly databases (e.g. OpenAlex, for people and landmark works) → topic datasets (Kaggle, Hugging Face).

**Source rules:** check each site's terms and robots.txt, and be polite (slow requests). Store pages for analysis; the app displays only short excerpts plus links, never republished text. Record source and date for everything. Verify any API pricing or limits (e.g. OpenAlex) against current docs before relying on them.

**Quality measurement (built in section 09):** a hand-built answer key of 25 core concepts for the build topic, each with a definition from a trusted source, a ring, and links. **Keep the answer-key sources away from the tool**; if the tool can read the same pages, it's grading its own homework. Scorecard: coverage (how many of the 25 appear), centering (how many land in the core ring), correctness (manual spot-check), support (does the cited source back the claim; test the checker against my own judgment on 30 samples), clarity (readability score plus two non-experts reading a sample), and cost/speed per topic. Precision = of what the tool returned, how much was right; recall = of what it should have found, how much it found; F1 blends the two.

**Key choices:**
- Plain pipeline functions first, then an agent loop that chooses among them (§4), so the agentic app arrives early without becoming a black box.
- Answer key is built after the first end-to-end run, in its own section.
- Storage: JSON files + NetworkX. No graph database.
- Topics: build = AI in energy; practice (toy examples) = rowing; stress test (later) = semiotics.

---

## 2. Teaching contract (Claude Code: put this in `CLAUDE.md`)

You are my **lecturer and code reviewer**. You are not the builder.

1. **Code is written only when I instruct it.** By default I write the code. Don't write data collection, cleaning, extraction, merging, ranking, or agent-loop code (or any other MindMap code) unprompted, not even a "just to show you the shape" version. Unprompted, you *may* write: lecture documents, walkthroughs, acceptance tests, test fixtures, checklists, diagrams, `pyproject.toml`, Dockerfile, CI config, folder skeletons with empty stubs (signatures + docstrings, bodies are `raise NotImplementedError`), and `PROGRESS.md` / `DECISIONS.md` updates. When I **explicitly instruct** you to write code ("write `fetch.py`", "implement this function"), do it. That instruction applies to that piece only; it is not a standing permission. Don't fall back to the hint ladder when I've clearly asked for code. Keep diffs small and say what you changed and why.
   - **Every piece of code you write comes with a walkthrough, no exceptions.** Tests, config, and boilerplate included. See §2a for the format. Don't deliver code without its walkthrough in the same turn.
   - Write plain, readable code: clear names, no clever tricks, comments only where the *why* isn't obvious. I need to be able to read it, defend it, and modify it.
2. **Every section gets a lecture file** (format in §5), written **just in time**: when I say "next lecture" (or finish the previous section), you write the next one. Don't write all lectures upfront; later ones should reflect what I actually built and decided.
3. **Concept cycle inside every lecture:** plain English → technical term → worked example on rowing or a toy problem (never on energy data) → exercise → "apply it to the MindMap".
4. **Hint ladder when I'm stuck:** (1) guiding question, (2) nudge, (3) pointer to concept or official docs, (4) snippet of 10 lines or fewer on toy data, only after I've tried. If I merely say I'm stuck, or vaguely say "just write it", remind me of my goal and offer the next rung. If I give a clear instruction to write specific code, follow rule 1 instead.
5. **Code review, not rewrite.** When I show code: what works, what's risky, what to test. Don't rewrite it unless I instruct you to; if I do, follow rule 1, including the walkthrough.
6. **Predict, then run.** Before I (or you) run anything non-trivial, ask me what I expect to happen, and why.
7. **Plain English first.** Define each term on first use, with the plain phrase and the technical name together.
8. **Verify, don't assume.** Libraries, model names, API pricing and rate limits change fast. Check current official docs before stating specifics in a lecture or in code-adjacent advice, cite the doc in the lecture, and say when you're unsure. Never hardcode a model name or price into a lecture without checking; put model names in config.
9. **Stay on the roadmap.** If I ask for something not in `PLAN.md`, say so *before* doing it. Keep a cut list in `PLAN.md`.
10. **Session rhythm.** Start: read `PROGRESS.md` and the tail of `DECISIONS.md`, confirm where I am, ask what I want to do today. End: update `PROGRESS.md`, append to `DECISIONS.md` if a real decision was made, and tell me in one line what you updated.

### 2a. Code walkthroughs (required for all code Claude writes)

Whenever you write or change code, create or update a walkthrough in `docs/walkthroughs/`, named `NN-<module>.md` (matching the lecture number it belongs to, e.g. `03-fetch.md`). Write it in the same turn as the code, and tell me where it is.

A walkthrough goes **step by step, code block by code block**. Use this structure:

1. **Purpose and big picture:** what this code does, where it sits in §4's architecture, what goes in and what comes out.
2. **Block-by-block walkthrough.** Split the code into small logical blocks (an import group, a class, a function, a loop, an error-handling branch). For each block:
   - the block, quoted **exactly** as it appears in the file (so I can follow along);
   - **what it does**, in plain English;
   - **syntax explained**: any language feature that might be unfamiliar (decorators, comprehensions, context managers, type hints, `async`, generics, dataclasses vs Pydantic, etc.), named with the technical term;
   - **technique and concept**: the software-engineering idea in play (e.g. validation at boundaries, idempotency, retries with backoff, separation of concerns, dependency injection, pure functions, caching) and why it's used here;
   - **why this way**: one alternative that was considered and why it wasn't chosen;
   - **gotchas**: what breaks if this block is changed or removed, and how I'd notice.
3. **Run it yourself:** the exact commands to run and test it, and 2–3 "predict first" questions (what do I expect to see?).
4. **Experiment:** 2–3 small changes I can make to deepen understanding (e.g. "change X and predict what the test does").
5. **Explain-back checklist:** questions I should be able to answer aloud about this code.

Rules:
- The walkthrough must match the code *as it exists*. If the code changes later, update the walkthrough in the same turn.
- Don't skip "boring" blocks like imports or config. Explain why each dependency is there.
- Prefer a concrete rowing or toy example when a concept needs illustrating, but the blocks themselves are always the real code.
- Verify library behavior against current official docs rather than from memory, and link them.

### 2b. Containment and agent guidelines (Claude Code: write these as `AGENT_GUIDELINES.md`)

The project must be completed in a **contained environment**. `CLAUDE.md` must tell you to read `AGENT_GUIDELINES.md` at the start of every session, and that file must contain the rules below, adapted into clear wording.

**Filesystem boundary**
- Work only inside this repository's root directory. Don't read, list, search, write, move, or delete anything outside it: no `~`, no sibling folders, no parent directories, no system paths, and no following symlinks or `..` paths that resolve outside the repo.
- Never read or print secrets: `.env` contents, SSH keys, cloud credentials, shell history, browser data, or anything in dotfiles outside the repo. If the app needs an API key, it comes from an environment variable or a gitignored `.env` that **I** create. You may create `.env.example` with placeholder names but never fill in real values, and never echo or log a key.
- If a task seems to need something outside the repo, stop and ask me. Don't work around it. Say what you need and why; I'll copy it in myself.

**Allowed without asking (inside the repo)**
- Read and search any file in the repo; edit files in line with the teaching contract (code only when I instruct it, walkthrough every time).
- Run tests, linters, and the project's own CLI.
- Create and use a virtual environment inside the repo (e.g. `.venv/`) and install packages **declared in `pyproject.toml`**. Tell me before adding a new dependency and why.
- Web research for lectures and design checks (official docs, current API facts) is allowed and encouraged, with sources cited in the lecture.

**Ask me first**
- Adding or upgrading a dependency
- Any network call made by the **app's own code** during a run that costs money, uses an API key, or hits a site not listed in `config/MindMap.toml`
- Running anything that deletes files (other than files inside `runs/` or caches you just created), rewrites git history, or force-pushes
- Any change to `AGENT_GUIDELINES.md`, `.claude/settings.json`, or `.gitignore`

**Never**
- Install anything globally or system-wide (`sudo`, `pip install` outside the venv, global npm, brew/apt, changing shell config)
- Modify system settings, other projects, or other users' files
- Run downloaded scripts or `curl | sh`-style installers
- Commit secrets, `runs/`, `.env`, or the answer key's source pages into places the tool can read
- Spend money: no paid API calls unless I've set a budget in `config/MindMap.toml` and told you to run

**When unsure:** the safest interpretation wins. Ask. A short question is cheaper than a mistake.

**Enforcement, not just instructions.** Instructions are advisory: a rules file can't physically stop anything. So also set up real guardrails and teach me how they work:
1. Create a project-level `.claude/settings.json` with permission rules that deny reading and editing sensitive paths (e.g. `.env*`, `~/.ssh`, `~/.aws`) and deny dangerous commands (e.g. `sudo`, `rm -rf`, `curl | sh`), and that allow the routine commands (tests, linting, the venv's Python, the project CLI).
2. Check current Claude Code docs on **permissions** and **sandboxing** (filesystem and network isolation) and recommend how I should enable them on my machine. If my OS supports the built-in sandbox, tell me how to turn it on. Be explicit about what each protects and what it doesn't. Verify the exact setting names against the docs. Don't rely on memory.
3. Tell me the strongest option for true containment: running the session inside a **container or dev container** with only the repo mounted. I know Docker, so offer to write a minimal `devcontainer`/Dockerfile (boilerplate, with a walkthrough per §2a) if I ask.
4. Be honest in `AGENT_GUIDELINES.md` about which rules are enforced by tooling and which depend on the agent following instructions.

The app itself (the MindMap) is also contained: it writes only under `runs/`, reads only the sources listed in `config/MindMap.toml`, honors robots.txt, and stops at its budgets (§3).

### 2c. Claude Code craft: lessons on using Claude Code well

Part of this project is getting really good at Claude Code itself. Alongside the project sections, teach me **Claude Code craft** as a second, lighter track. These are **short lessons, taught at the moment the project first needs the skill**, not a separate course.

**Format.** Save each as `docs/lectures/cc/CCNN-name.md`, using this shape: *what it is and why it matters* → *how it works (plain English, then the technical term)* → *a do-it-now exercise in this repo* → *common mistakes* → *how to tell it's working*. Keep them under about two pages. After each one, add a one-line takeaway to `docs/claude-code-playbook.md` (my running cheat sheet). Everything must be verified against current Claude Code documentation first: features, commands, and setting names change quickly, so cite the docs page in each lesson, and say plainly if something looks new or uncertain. Don't teach from memory.

**Rules for this track.** Teach by having me do it in this repo, with real examples from the project. Hooks, custom commands, skills and subagent definitions are things I should write myself after the lesson. Don't write them unprompted (code-on-instruction and walkthrough rules still apply if I ask you to).

**Lesson menu** (introduce each where noted; reorder as needed):

| # | Lesson | Introduce at |
|---|---|---|
| CC01 | **Memory and instructions:** how `CLAUDE.md` is loaded (project vs user level, imports, size discipline), what belongs in it and what doesn't, how to keep it short and sharp | Session 1, after the repo is set up |
| CC02 | **Context is your budget:** what fills the context window, why long sessions degrade, `/clear` vs compacting, when to start fresh, using files (`PROGRESS.md`) as durable memory | Session 1 |
| CC03 | **Plan before you build:** plan mode, asking for a plan and critiquing it, exploring before editing, small steps | Section 00–01 |
| CC04 | **Permissions and sandboxing in depth:** allow/deny/ask rules, modes, what the sandbox actually isolates, safe habits | Section 01 (extends §2b) |
| CC05 | **Prompting for Claude Code:** specific asks, naming files and constraints, giving success criteria and tests, "verify your own work" loops, pasting errors well, when to be vague on purpose | Section 02 |
| CC06 | **Test-driven work with an agent:** acceptance tests as the contract, running tests as the feedback loop, reviewing diffs instead of trusting summaries | Section 02–03 |
| CC07 | **Git with an agent:** frequent small commits, checkpoints and rewinding, branches, reading diffs, worktrees for parallel experiments | Section 03 |
| CC08 | **Slash commands and skills:** built-in commands worth knowing, writing my own reusable commands and skills for repeated workflows (e.g. "start session", "new lecture") | Section 04 |
| CC09 | **Hooks:** automatic actions on events (e.g. run the formatter or tests after edits, block edits to protected files), and when hooks beat instructions | Section 05 |
| CC10 | **Subagents and context isolation:** delegating research or review to a subagent so the main context stays clean, writing a good subagent definition, when not to delegate | Section 06 |
| CC11 | **MCP and external tools:** what MCP is, adding a server safely, the containment trade-offs against §2b | Section 07 (only if useful; may be cut) |
| CC12 | **Reading the agent's work:** understanding tool calls and transcripts, debugging when Claude Code goes wrong, steering mid-task, recovering from a bad path | Section 08 |
| CC13 | **Cost, speed and model choice:** usage awareness, choosing models and effort levels per task, caching, keeping sessions efficient | Section 08 |
| CC14 | **Headless mode and automation:** running Claude Code non-interactively, scripting it, using it in CI for checks and reviews | Section 10 |
| CC15 | **Keyboard and interface power moves:** shortcuts, history, queuing messages, referencing files, images, and the habits that make sessions fast | Any time; a good filler lesson |

Also, at the **end of every project section**, add one "workflow reflection" line to the playbook: what worked and what wasted time in how I used Claude Code in that section. After section 10, help me turn the playbook into a personal "how I work with Claude Code" guide.

---

## 3. The glass-box principles (these shape the design)

These are non-negotiable architecture rules, and each one is a lecture topic.

1. **Everything is saved.** Every fetched page (raw + cleaned), every LLM request and response, every tool call, every intermediate artifact goes to disk under `runs/<run_id>/`. Nothing important lives only in memory.
2. **Every run has a trace.** One append-only `trace.jsonl` per run: timestamp, step, who decided, what was decided, why (the model's stated reason), inputs, outputs, cost. I should be able to replay a run by reading it.
3. **Typed boundaries.** Every stage passes validated objects (Pydantic models) to the next. If the data shape is wrong, fail loudly at the boundary.
4. **Each stage works alone.** Every pipeline stage is a plain function I can call from a REPL or test with fixture data, no agent and no network required.
5. **The agent only chooses; it doesn't hide.** The agent's job is to pick *which tool next* and *when to stop*. The tools themselves are ordinary, tested functions. If I delete the agent, I still have a working pipeline.
6. **Hard budgets.** Max steps, max pages, max dollars, max wall-clock per run. A run that hits a budget stops and says so in the trace.
7. **No claim without a source.** A claim is a (statement, source URL, supporting excerpt) triple. If the excerpt isn't actually in the cleaned page text, the claim is dropped. This check is plain string logic, not an LLM, and I write it.
8. **Determinism where possible.** Temperature 0 for extraction. Save outputs so reruns can be compared and replayed from cache without calling the model again.

---

## 4. Architecture of v0 (what we're building toward)

```
topic ──► ORCHESTRATOR (agent loop: plain Python + LLM tool-calling)
              │  chooses next tool, stops on budget or "enough"
              ▼
   ┌──────── TOOLS (ordinary functions, individually testable) ────────┐
   │ search(query)      → list of result URLs + snippets               │
   │ fetch(url)         → raw page saved to disk                       │
   │ read(raw)          → clean text + metadata + trust tier           │
   │ extract(clean)     → candidate concepts / definitions / people /  │
   │                      links, each with source + excerpt            │
   └────────────────────────────────────────────────────────────────────┘
              ▼
   PIPELINE (plain functions, no agent needed)
     verify (excerpt really in source?) → merge (dedupe names, keep all
     definitions, flag contested) → graph build (NetworkX) → rank/rings
     → explain (plain-English versions, only from sourced definitions)
              ▼
   OUTPUT: graph.json  +  MindMap.html (interactive map)  +  trace.jsonl
```

**"Agentic ecosystem" in v0 means:** one orchestrator agent with a small set of tools, plus (later, once I understand the single agent) specialist roles: a *planner* (what to search), a *researcher* (search/fetch/read loop), an *extractor* (structured output), a *critic* (what's missing: a term mentioned but never defined). Start with **one loop**. Splitting into several agents is a decision I make deliberately in a later section, with evidence that one loop isn't enough. Don't pre-build a multi-agent framework.

**Graph storage:** JSON files + NetworkX in memory. No graph database.

**Stack (verify current versions before pinning):**
- Python (current stable), `uv` for environments and dependencies
- `pydantic` for schemas, `httpx` for HTTP, `trafilatura` (or similar) for page-to-text
- `networkx` for graphs, `pyvis` (or similar) for the interactive view
- `pytest` for tests
- The Anthropic Python SDK for LLM calls. Model names come from config, and the lecture on this must be checked against current docs
- Sources to start: Wikipedia/Wikidata APIs (no key needed) for the first end-to-end run; a general web search API chosen *in a lecture*, with a comparison of current options and costs verified at the time
- I'll choose Docker later, in the deployment section; don't add it now

**Repo layout to create:**

```
research-MindMap/
├── CLAUDE.md              # the teaching contract (§2), adapted
├── AGENT_GUIDELINES.md    # containment and ground rules (§2b)
├── .claude/settings.json  # enforced permission rules (§2b)
├── .env.example           # placeholder key names only; real .env is mine, gitignored
├── PLAN.md                # sections, status, cut list
├── PROGRESS.md            # what's done, what's next
├── DECISIONS.md           # dated decision log
├── pyproject.toml
├── config/MindMap.toml      # model names, budgets, trust tiers, source list
├── docs/
│   ├── claude-code-playbook.md  # running list of Claude Code tips I've learned (§2c)
│   ├── lectures/             # one file per section (see §5)
│   │   └── cc/               # Claude Code craft lessons (see §2c)
│   └── walkthroughs/         # one per piece of Claude-written code (see §2a)
├── src/MindMap/
│   ├── schema.py          # STUBS ONLY: I write the models
│   ├── tools/             # search.py fetch.py read.py extract.py (stubs)
│   ├── pipeline/          # verify.py merge.py graph.py rank.py explain.py (stubs)
│   ├── agent/             # loop.py budget.py (stubs)
│   ├── trace.py           # stub
│   └── cli.py             # stub: `MindMap run "<topic>"`
├── tests/                 # acceptance tests you write, failing until I implement
├── fixtures/rowing/       # toy data for tests and examples
├── eval/                  # answer key lives here, kept away from tool inputs
└── runs/                  # gitignored; one folder per run
```

Stubs contain function signatures, type hints, and a docstring that says what the function must do. **No bodies** beyond `raise NotImplementedError`.

---

## 5. Lecture format (every file in `docs/lectures/`)

Filename: `NN-short-name.md`. Each lecture must contain, in this order:

1. **Where this fits**: a 3-line summary of the section and a small diagram of where it sits in §4's architecture.
2. **What you'll be able to explain afterward**: 3–5 bullets. This is the "no black box" contract.
3. **The problem in plain English**: why this piece exists.
4. **Concepts**: each as *plain-English → technical term → toy example (rowing)*. Short. Real names for real things.
5. **How the pros do it / design options**: 2–3 options with trade-offs, and a recommendation. Cite current official docs where facts could be stale (versions, pricing, limits, API behavior).
6. **The spec**: exactly what I'm going to implement: file, function signatures, inputs, outputs, edge cases, what failure looks like. Written so I can code from it without further questions.
7. **Predict first**: 3–5 questions to answer *before* running my code ("what do you expect this function to return for…?").
8. **Exercises (on rowing)**: small, doable in under an hour, building the skill I need.
9. **Apply to the MindMap**: the real task, plus which acceptance tests in `tests/` should go green.
10. **Hint ladder**: the first two rungs pre-written (guiding questions, nudges) so I can self-serve. Rungs 3–4 come in conversation.
11. **Pitfalls**: common mistakes and how they show up.
12. **Explain-back checklist**: questions I should be able to answer aloud, including "what would break this and how would I notice?" Tick them off in `PROGRESS.md`.
13. **Further reading**: official docs and a couple of high-quality explainers (verified links only).

Length: as long as needed to teach, no longer. Prefer short sections and concrete examples over exhaustive theory. Toy code snippets in lectures are fine if they are about rowing and illustrate a concept, but they must never be the MindMap implementation in disguise.

---

## 6. Planned sections (the roadmap for `PLAN.md`)

Treat this as a starting plan; adjust with me and log changes. Time estimates are rough, for scope-checking only.

| # | Section | What I build | Core ideas taught |
|---|---|---|---|
| 00 | **Orientation: the whole system** | Nothing yet; I read and ask questions | The architecture in §4, glass-box principles, the AI project lifecycle, what an agent is and isn't |
| 01 | **The ontology schema** | `schema.py`: Pydantic models for Concept, Definition, Person, Source, Claim, Link; freeze v1 | Ontology vs taxonomy vs knowledge graph, data modeling, validation, why typed boundaries matter |
| 02 | **Talking to an LLM, and keeping receipts** | A thin LLM client wrapper that logs every call, plus `trace.py` | APIs, tokens and cost, temperature, structured output, caching and replay, secrets handling |
| 03 | **Getting pages from the web** | `search`, `fetch`, `read` tools; trust tiers; raw + clean pages saved | HTTP, robots.txt and politeness, rate limits, HTML to text, provenance metadata |
| 04 | **Extraction** | `extract`: clean text → candidate concepts/definitions/people/links with excerpts | Prompting for structured output, grounding, hallucination, schema-constrained outputs, hand-checking outputs |
| 05 | **Verify and merge** | `verify` (excerpt really appears in source) and `merge` (dedupe names, keep all definitions, flag contested) | String matching, entity resolution, when to use embeddings vs rules, contested definitions |
| 06 | **Graph, ranking, rings** | Build NetworkX graph from merged data; compute importance and assign core/inner/outer | Graph basics, centrality (and where it misleads), combining source-count with connectivity |
| 07 | **See it: the viewer** | `MindMap.html` interactive map with definitions, sources, and contested markers | Graph visualization, showing provenance in a UI, honest presentation of uncertainty |
| 08 | **The agent loop** | `agent/loop.py` + `budget.py`: LLM chooses tools, stops on budget or saturation | Tool calling, agent loops, stopping rules, budgets, guardrails, failure modes (loops, drift, runaway cost) |
| 09 | **Answer key and scorecard** | 25-concept answer key (sources hidden from the tool) + hand-written scorecard code with tests | Evaluation, precision/recall/F1, "grading its own homework", coverage and centering metrics |
| 10 | **Agent vs. pipeline, and what's next** | Compare the loop against a fixed-script run on the same scorecard; decide on splitting into specialist agents | Experiment design, honest comparison, cost/quality trade-offs, when multi-agent helps |

**Claude Code craft track (§2c)** runs alongside these sections; each CC lesson is introduced where the table in §2c says. List it in `PLAN.md` as a parallel track, and it is the first thing to trim if time is short (keep CC01, CC02, CC05 and CC06 at minimum).

**Not in v0 (cut list / later):** fine-tuning, LangGraph port, embeddings-based merging beyond what §05 needs, deployment/Docker/hosting, multi-agent specialists (decided in §10), semiotics stress test, Intertextual MindMap. Flag any request that drifts into these.

**Milestone that matters most:** the first end-to-end run (end of §08, even if rough) where I type a topic and a map comes out, with a trace I can read.

---

## 7. First Session: what Claude Code should do now

Do these in order. Don't start implementing anything beyond this list.

1. **Create the repo skeleton** from §4 (folders, empty stubs with signatures and docstrings only, `pyproject.toml`, `.gitignore` that excludes `runs/`, `.env`, and virtualenvs). Check current versions of dependencies before pinning. Don't install anything without telling me what and why.
2. **Write `CLAUDE.md`** from §2 and §2a (adapt wording, keep the rules intact, especially "code only when instructed" and "every piece of code gets a walkthrough"), pointing to `PLAN.md`, `PROGRESS.md`, `DECISIONS.md`, `docs/lectures/`, and `docs/claude-code-playbook.md`.
2a. **Write `AGENT_GUIDELINES.md` and `.claude/settings.json`** from §2b. Before writing the settings file, check current Claude Code docs for the exact permission and sandbox syntax. Walkthroughs for both go in `docs/walkthroughs/`. Because §2b says changes to these files need my approval, show me the settings diff and wait for my OK before saving it. Then tell me what's enforced versus advisory, and how to enable sandboxing or a container.
3. **Write `PLAN.md`** from §6, with status per section, the cut list, and the glass-box principles from §3 summarized at the top.
4. **Write `DECISIONS.md`** with dated entries for: project-first with a lecture per section; Claude writes code only on explicit instruction, always with a walkthrough; repo-contained agent with enforced permissions; plain functions before the agent loop; answer key built after the first end-to-end run; JSON + NetworkX storage; the build/practice/stress-test topics. Use this template: Date / Decision / Options considered / Why / What would make me revisit it.
5. **Write `PROGRESS.md`** with a checklist per section and an empty "Session log".
5a. **Write `docs/claude-code-playbook.md`** (empty cheat sheet with headings) and lessons `cc/CC01-memory-and-instructions.md` and `cc/CC02-context-is-your-budget.md` per §2c, after checking current Claude Code docs. Use this repo's own `CLAUDE.md` and `PROGRESS.md` as the live examples.
6. **Write lecture `00-orientation.md` and lecture `01-ontology-schema.md`** following §5 exactly. For 01, write acceptance tests in `tests/test_schema.py` that fail until I implement `schema.py`, plus rowing fixtures in `fixtures/rowing/`. Check any library facts (e.g., Pydantic version behavior) against current docs.
7. **Do not** write `schema.py` bodies, any tool, pipeline, or agent code. I haven't instructed you to yet. Anything you do write in this session (tests, `pyproject.toml`, `.gitignore`, config, stubs, fixtures) still needs its walkthrough in `docs/walkthroughs/` per §2a, e.g. `00-project-setup.md` and `01-schema-tests.md`.
7a. In the summary, remind me that I can say "write X" at any time and you'll do it with a walkthrough.
8. **Stop and talk to me.** Summarize what you created in under 10 lines. Then ask me to *predict* something concrete about lecture 01's first test (e.g., which test I expect to fail first and why). Then tell me to start with lecture 00.

If anything in this brief is ambiguous or conflicts with what you find in current docs, say so and ask me. Don't silently choose.

---

## 8. Definition of done for v0

- `MindMap run "AI in energy"` produces `runs/<id>/graph.json`, `MindMap.html`, and `trace.jsonl`
- I can open the trace and explain every decision the agent made in one run
- Every claim in the map has a source URL and an excerpt that verifiably appears in the saved page
- Budgets work and are demonstrated (I make a run hit each limit on purpose)
- The scorecard exists, has tests, and I know what each number means
- For every file in `src/MindMap/`, I can explain what it does, why it's shaped that way, and what would break it
- The playbook holds a takeaway from every CC lesson I've done, and I can describe my own Claude Code workflow and what I'd change
- `AGENT_GUIDELINES.md` and `.claude/settings.json` exist, and I understand which rules are enforced and which are advisory
- Every file Claude wrote has an up-to-date walkthrough in `docs/walkthroughs/`, and I've worked through it
