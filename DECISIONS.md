# Decision log

Template: Date / Decision / Options considered / Why / What would make me revisit it.

---

## 2026-11-22: Project-first, one lecture per section
- **Decision:** Build the product; learn each concept from a just-in-time lecture per section.
- **Options:** A course first, then the project; project with no lectures.
- **Why:** Jiffy wants a product and understanding of every part, not a course.
- **Revisit if:** Lectures become a bottleneck or stop reflecting what was actually built.

## 2026-11-22: Claude writes code only on explicit instruction, always with a walkthrough
- **Decision:** Jiffy writes the MindMap code. Claude writes lectures, tests, fixtures, stubs, config and walkthroughs; code on request, with a walkthrough.
- **Options:** Claude builds and Jiffy reviews; fully hands-off Claude.
- **Why:** The "no black boxes" promise needs Jiffy to author and defend the code.
- **Revisit if:** Boilerplate dominates Jiffy's time without teaching value.

## 2026-11-22: Repo-contained agent with enforced permissions
- **Decision:** `AGENT_GUIDELINES.md` plus `.claude/settings.json` rules and sandbox; dev container as the strongest option.
- **Options:** Instructions only; container only.
- **Why:** Instructions are advisory; tooling enforces what it can. Bash deny rules are not a security boundary, so the sandbox matters.
- **Revisit if:** The sandbox blocks legitimate work often, or a container becomes easier to run.

## 2026-11-22: Plain pipeline functions before the agent loop
- **Decision:** Build tools and pipeline as ordinary functions (§01–07); the agent loop (§08) only chooses among them.
- **Options:** Agent-first; framework (LangGraph) first.
- **Why:** The agent stays inspectable; deleting it leaves a working pipeline.
- **Revisit if:** The fixed pipeline can't express a needed behaviour (decided with evidence in §10).

## 2026-11-22: Answer key built after the first end-to-end run
- **Decision:** Section 09, after §08's first run; its sources are kept away from the tool.
- **Options:** Key first.
- **Why:** Avoids grading the tool's own homework and designing around a key before seeing real output.
- **Revisit if:** Early sections need a target to judge quality.

## 2026-11-22: JSON files + NetworkX storage
- **Decision:** No graph database.
- **Options:** Neo4j or similar.
- **Why:** v0 scale is small; files are inspectable and diffable.
- **Revisit if:** Maps grow past what memory/JSON handle comfortably.

## 2026-11-22: Topics
- **Decision:** Build = AI in energy; practice (toy examples) = originally rowing, superseded 2026-11-22 (see below); stress test (later) = semiotics.
- **Why:** Real target, a safe toy domain, and a hard abstract case.
- **Revisit if:** The build topic proves too narrow or too broad.

## 2026-11-22: Layout choices made at bootstrap (flagged for Jiffy to confirm)
- **Decision:** Repo root is this folder (`MindMapper/`), not `research-MindMap/`. Package directory is `src/MindMap/` exactly as in the brief (import name `MindMap`); the distribution name in `pyproject.toml` is `mindmap`. Python `>=3.12` because `networkx` 3.7 requires it. `uv` was not found on this machine, so nothing is installed yet. Tests run via `pytest` with `pythonpath = ["src"]`.
- **Options:** lowercase `mindmap` package (PEP 8 style); `pip` + venv instead of `uv`.
- **Why:** Follow the brief literally where it was explicit; flag the rest.
- **Revisit if:** The mixed-case package name causes friction, or Jiffy prefers a different tool.

## 2026-11-22: Simple everyday examples, not always rowing
- **Decision:** Lectures, exercises and fixtures use simple, plain-English examples from everyday life (bicycles, kitchens, libraries, timetables), chosen per concept for clarity, instead of rowing every time. Test fixtures moved from `fixtures/rowing/` to `fixtures/toy/` and now use a bicycle theme. Build topic (AI in energy) and later stress test (semiotics) are unchanged.
- **Options:** Keep rowing; pick one new practice topic.
- **Why:** Jiffy finds the repeated rowing examples distracting; the goal is understanding, and the best example differs per idea.
- **Revisit if:** Mixed examples make fixtures or lectures feel inconsistent.

## 2026-11-22: Lecture standard raised (docs/lecture-standard.md)
- **Decision:** Every lecture follows `docs/lecture-standard.md`: each concept gets its own subsection with four labelled parts (plain English, technical term, worked example with real values, in this project); process steps list input, output, file, failure and principle; exercises name the concept they practise, show a worked example first, supply their data, define "done", and have an answer key (kept at the end of the lecture). Lectures 00 and 01 were rewritten to this standard; toy code in them was run before inclusion. Corrected a mistake in the first draft of lecture 01: the tests can't partly pass before all ten imported names exist, so the build order now starts by adding empty models.
- **Options:** Keep the compact 13-part format; add detail only on request.
- **Why:** Jiffy found the first lectures vague, with merged concept bullets and exercises that were hard to start.
- **Revisit if:** Lectures become too long to finish in a sitting; then split them rather than thin them.

## 2026-11-22: Claude Code lessons follow the lecture standard too
- **Decision:** CC01 and CC02 were rewritten to the lecture standard (four-part concepts, worked-example exercises with answer keys). This replaces the brief's "under about two pages" guideline for CC lessons; length now follows depth. Claims taken from model-made summaries of the Claude Code docs are marked *(summary)* in the lessons.
- **Options:** Keep CC lessons short and light.
- **Why:** Jiffy asked for the same depth and clarity as the main lectures.
- **Revisit if:** CC lessons crowd out project time; the CC track is the first thing to trim (see `PLAN.md`).

## 2026-11-22: Added CC00, a from-zero Claude Code getting-started lesson
- **Decision:** New lesson `docs/lectures/cc/CC00-getting-started.md` precedes CC01. It covers the desktop app and terminal, sessions, prompts, permission prompts, stopping and undoing, modes and plan mode, slash commands, `@` and `!`, and the full session routine. Suggested order: CC00, lecture 00, CC01, CC02, lecture 01.
- **Options:** Fold the basics into CC01; point to the official quickstart only.
- **Why:** Jiffy is new to Claude Code; later lessons assume these mechanics.
- **Revisit if:** The desktop app's labels change; parts of CC00 come from summarised docs and are marked *(summary)*.

## 2026-12-18: Removed the playbook
- **Decision:** No more running Claude Code cheat sheet. Removed the playbook, the per-lesson takeaway line and the per-section "workflow reflection" line from `CLAUDE.md`, the CC lessons, `README.md` and `PROGRESS.md`. `docs/claude-code-playbook.md` was deleted with Jiffy's OK; `BOOTSTRAP.md` is the original brief and still mentions it.
- **Why:** Jiffy already takes notes by hand; the extra file duplicated them.
- **Revisit if:** Hand notes become hard to find.

## 2026-12-18: Exercises are optional
- **Decision:** Lectures no longer require exercises. Learning path is reading, hand-written notes, follow-up questions in chat, and building. Existing lectures (00, 01, CC00 to CC02) keep their exercises but section 9 is now marked optional; the rules in `CLAUDE.md`, `docs/lecture-standard.md`, `README.md` and `PLAN.md` say the same. Future lectures may include a short optional section or omit it.
- **Options:** Delete the exercises from existing lectures; keep them mandatory.
- **Why:** Jiffy prefers notes, chat and building over exercises. Predict-first questions (lecture section 8, and the "predict, then run" rule) are optional too.
- **Revisit if:** Concepts don't stick without practice.

## 2026-12-18: v0 environment = pip + venv
- **Decision:** Use `python -m venv .venv` and `pip install` for v0. No `uv`, no conda environment manager for the project. Dependencies stay declared in `pyproject.toml`.
- **Options:** `uv` (fast, lock file, not installed); conda/miniconda (already on this machine under `/opt/anaconda3`).
- **Why:** Python 3.13 satisfies `>=3.12`; venv needs no new install; the project is pure Python with pip-installable libraries.
- **Revisit if:** A dependency needs a non-Python binary, or we want a lock file (then `uv`).

## 2026-12-21: Schema v1 frozen
- **Decision:** The models in `src/MindMap/schema.py` are version 1. Later stages build on them; any change gets its own entry here.
- **Options:** Keep it open until the extractor exists.
- **Why:** 35/35 tests pass and Jiffy has read the lecture and walkthrough.
- **Revisit if:** A later stage needs a field or rule the schema cannot express.

## 2026-12-21: Repeatability comes from replay, not temperature 0
- **Decision:** Principle 8 now reads "save every model reply and replay it when the exact same request repeats". `temperature` was removed from `config/MindMap.toml`; `PLAN.md`, lecture 00, lecture 02, walkthrough 00 and the `extract.py` stub docstring match. `BOOTSTRAP.md` (original brief) still says temperature 0.
- **Options:** Keep the old wording and pick an older model that still accepts it.
- **Why:** Current Claude models reject non-default sampling settings (https://platform.claude.com/docs/en/about-claude/model-deprecations).
- **Revisit if:** The API offers a repeatability setting again.

## 2026-12-21: The Pydantic guide is the model for all teaching
- **Decision:** Lectures and walkthroughs copy the style of `docs/pydantic-explained.md`: the whole idea in one minute, one growing everyday example, one new idea per section, code followed by its real output, traps and limits stated, and a cheat sheet. Flows are Mermaid flowcharts and comparisons are tables; no text-drawn diagrams. The rules are in `docs/lecture-standard.md`, and `CLAUDE.md` points to them. Lecture 02 and walkthrough 02 were rewritten to match; the spec and tests did not change.
- **Options:** Keep the denser format and write separate guides for hard topics.
- **Why:** Jiffy found the guide much clearer than the earlier documents.
- **Revisit if:** Documents become too long to finish in a sitting; then split them.

## 2026-12-27: The app's contact details are the project's public repository
- **Decision:** The `User-Agent` names the project's public git repository page. No personal email address. The page must exist before the app visits a real website.
- **Options:** An email address made for the project; Jiffy's own address.
- **Why:** Wikimedia asks for an email address, a website or a wiki user (https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy). A repository page is a website and keeps personal details private.
- **Revisit if:** A site asks for an email address, or the repository stays private.

## 2026-12-27: Use Wikipedia's search API, following its own rules
- **Decision:** `search` calls `/w/api.php`. `fetch` always follows `robots.txt`. For the API we follow the Robot policy: a named client with contact details, one request at a time, 5 seconds before every search, stop on 429, and no whole pages through the API.
- **Options:** Don't use the API (type in addresses by hand until another search provider is chosen).
- **Why:** The Robot policy (https://wikitech.wikimedia.org/wiki/Robot_policy) sets limits for robots using this API, and the API guidelines require no permission in advance. `robots.txt` closes `/w/`, and no page read says outright that API users are exempt, so this is our interpretation.
- **Revisit if:** Wikimedia says otherwise, blocks us or changes its rules, or a run needs many more searches.

## 2026-12-27: Download with httpx for v0
- **Decision:** `fetch` uses `httpx`, one page at a time.
- **Options:** Several at once with async `httpx`; Scrapy; Crawlee; Crawl4AI; Firecrawl (compared in lecture 03, section 6).
- **Why:** At this size, polite waiting is the limit, not the library. The code stays small enough to read in full.
- **Revisit if:** Runs need many sites or hundreds of pages (see "Future initiatives" in `PLAN.md`).

## 2026-12-27: Lectures and walkthroughs become a main file plus parts
- **Decision:** Each lecture and walkthrough has a short main file and a folder of parts. Each part answers one question, follows it to a real conclusion, and leads to the next. The fixed list of 16 sections and the four labelled parts per concept are dropped. Rules in `docs/lecture-standard.md`; `CLAUDE.md` matches. Lecture 04 and its tests walkthrough were rewritten this way.
- **Options:** Keep single files and only improve the writing.
- **Why:** Jiffy found the first version of lecture 04 cryptic, arbitrarily divided, inconclusive (prompt injection was named but not worked through), and overwhelming as one long file.
- **Revisit if:** Jumping between files becomes a nuisance.

## 2026-12-27: What the extractor collects
- **Decision:** Concepts are ideas, methods, devices and measures, at most 15 per page. Companies, products, places and events are left out. People are included only if the page says they shaped the topic.
- **Options:** Include companies and events; let the model decide what counts.
- **Why:** The map is for newcomers, who need the ideas first. Jiffy left the choice to Claude's judgement. The rule is in `SYSTEM_PROMPT` in `extract.py`.
- **Revisit if:** Checking real pages by hand shows that useful items are missing.

## 2026-12-27: Claude is the primary developer
- **Decision:** Claude writes the code, tests, lectures and walkthroughs. Jiffy directs the work, makes the design decisions, and writes code by hand only when they say so. Everything else in the teaching contract stays. Changed in `CLAUDE.md`, `README.md` and `PLAN.md` (principle 7 no longer says "written by Jiffy"). `BOOTSTRAP.md` keeps the original brief.
- **Options:** Keep asking for each file separately (how sections 01 to 04 were built).
- **Why:** Jiffy's instruction. The promise is unchanged: they must be able to explain every file.
- **Revisit if:** Reading alone isn't enough to explain the code.

## 2026-12-27: Merge by name and stated aliases
- **Decision:** Two concepts are the same if their names match apart from capitals, hyphens or spacing, or if a page gives one name as another name for the other. An alias that fits two concepts is left unmerged and noted in the trace.
- **Options:** Same name only; also similar meaning, using embeddings.
- **Why:** Free, repeatable and easy to explain. Jiffy expects to use embeddings later (see "Future initiatives" in `PLAN.md`).
- **Revisit if:** Real runs show many duplicates that share no name.

## 2026-12-27: v0 doesn't guess whether a concept is contested
- **Decision:** Merge keeps every definition side by side and leaves `contested` false.
- **Options:** Let a model compare the definitions; flag definitions that share few words.
- **Why:** Plain code sees different wording, not different meaning. A model's judgement costs money and can't be fully checked.
- **Revisit if:** Real maps show disagreements that a reader would miss.

## 2026-12-27: Schema v2 keeps the proof
- **Decision:** `Definition` gets a required `excerpt`. `Person.why_they_matter` becomes a list of `Claim`s (statement, address, quote), and `source_urls` goes, because each claim has its address.
- **Options:** Keep v1, and show only the page's address for definitions and people.
- **Why:** The definition of done asks for a source *and* an excerpt for every claim. v1 would have lost the quote after checking it. No real run had been saved, so nothing breaks.
- **Revisit if:** A later stage needs something the schema can't express.

## 2026-12-27: What counts as proof
- **Decision:** A quote must have at least 3 words, and all its words and signs must be on the saved page in the same order, without gaps. Forgiven: capitals, spacing, footnote marks such as `[1]`, and the style of quote marks and dashes. Not forgiven: anything else, including commas and `[citation needed]`. The page's own words replace the model's. Other names, speakers and people must be named on the page.
- **Options:** Letter for letter (loses honest quotes, and accepts "made with" inside "made without"); a similarity score (can't be explained as a reason).
- **Why:** A lost card is a smaller problem than a false one, and every rejection is in the diary. Claude's choice, within principle 7.
- **Revisit if:** The first real pages lose good cards to one small habit of the model.

## 2026-12-30: Model, budget and page for the first real try
- **Decision:** Claude Opus 5.6, at most 1 dollar in total, on Wikipedia's "Smart grid" page with the topic "AI in energy". The model and its prices are in `config/MindMap.toml`.
- **Options:** Sonnet 5.6 (half the price) or Haiku 5.5 (about a fortieth); 0.50 or 5 dollars; other pages.
- **Why:** Anthropic suggests starting with Opus, and its result is a baseline for judging cheaper models. For one page, the difference is cents.
- **Revisit if:** A cheaper model does as well on the same page. That matters for full runs of 40 pages.

## 2026-12-30: The budget also looks ahead
- **Decision:** `one_page.py` refuses a new question if the most it could cost doesn't fit in what's left of `max_usd`. Costs of earlier tries are read from the diary. Saved answers are always allowed.
- **Options:** Only look back, as `call_llm` does.
- **Why:** Looking back only, a run at 0.99 dollars could still start a question of 0.40. To be moved into `Budget` in section 08.
- **Revisit if:** The worst-case estimate stops too many useful questions.

## 2026-12-30: Two repairs after the first real page
- **Decision:** An other name also counts if the page has its regular plural (-s, -es, -ies). Quotes, people and speakers stay strict. `read` leaves out Wikipedia's list of footnotes; the marks such as `[1]` stay.
- **Options:** Ask the model for names exactly as written; remove footnotes by how their lines begin (missed 15 of 168).
- **Why:** The check threw out "ANN" and "neural network", which `merge` needs. The footnotes were 30% of the text, cost money and explain nothing.
- **Revisit if:** Good names are still lost to irregular plurals, or another site's footnotes get in.

## 2026-12-30: Models are chosen per task, and can be local
- **Decision:** The settings say which model does which job. Extraction is compared between Claude Sonnet 5.6 and a local model through Ollama, on the same page with the same instructions. Sonnet is the default until then; Opus stays available as a baseline.
- **Options:** Only Claude models; other paid providers (OpenAI, Google), not compared yet; a model on a rented cloud machine.
- **Why:** Jiffy found 21 cents a page too expensive, and the provider had never been a real choice: it came from `BOOTSTRAP.md`. `verify` checks quotes in the same way for every model, so they can be compared fairly.
- **Revisit if:** Neither is good enough at an acceptable cost. Then compare other providers.

## 2026-12-30: Claude runs what is free
- **Decision:** Claude runs every command that costs nothing. Jiffy does only what costs money, needs their password or key, publishes, or installs something on the computer. What the sandbox can't do runs in a visible tab of the Terminal panel.
- **Options:** Keep handing commands to Jiffy.
- **Why:** Jiffy's instruction: too many commands to run by hand.
- **Revisit if:** A command that seemed free has a cost or a side effect.

## 2026-12-30: Develop with the model we'll deploy
- **Decision:** No local model. Extraction is compared between Claude Haiku 5.5 and Sonnet 5.6, with Opus 5.6 as the baseline. This replaces the local part of the decision above; choosing a model for each task stays.
- **Options:** A local model for development and a hosted one for the web page; low-cost models from OpenAI, Google or open-model hosts (offered, not chosen now).
- **Why:** Jiffy wants others to use MindMapper as a web page. Instructions tuned for one model can't be assumed to work for another. Cost for each map: roughly 0.20 dollars with Haiku, 3.50 with Sonnet and 6.50 with Opus, for 40 very long pages.
- **Revisit if:** Haiku misses too much and Sonnet costs too much.

## 2026-12-30: One folder for each document, one number for each walkthrough
- **Decision:** Every lecture and walkthrough is a folder that starts with `0-overview.md`. Walkthroughs get one running number across all sections, in reading order. `docs/README.md` lists everything in order. Lectures keep the number of their section.
- **Options:** Keep the section's number for walkthroughs and add a letter (05a, 05b).
- **Why:** Jiffy found repeated numbers confusing and couldn't tell what to read first.
- **Old and new names:** 00-project-setup is 01, 00-agent-guardrails 02, 01-schema 03, 01-schema-tests 04, 02-trace 05, 02-llm 06, 02-llm-tests 07, 03-web 08, 03-fetch 09, 03-read 10, 03-search 11, 03-web-tests 12, 04-extract 13, 04-extract-tests 14, 05-verify 15, 05-merge 16, 05-verify-merge-tests 17, 05-first-page 18, 05-model-choice 19.
- **Revisit if:** A new walkthrough has to go between two old ones.

## 2026-12-30: Sonnet 5.6 reads the pages
- **Decision:** Claude Sonnet 5.6 does the extraction. It stays the default in `config/MindMap.toml`.
- **Options:** Opus 5.6 and Haiku 5.5. All three read the same page (Smart grid) and were compared without their names. No quote was invented by any of them.
  - Opus: 7 concepts, 0.21 dollars with the footnotes, about 0.15 without.
  - Sonnet: 11 concepts, 0.08 dollars. The clearest explanations; found nearly everything that Opus found, and more.
  - Haiku: 15 concepts, 0.004 dollars. Too broad, several entries that explain nothing, and it missed the AI-based protection system.
- **Why:** The best result of the three, at about half the price of Opus. Jiffy's decision, on Claude's recommendation.
- **Revisit if:** Maps get too expensive for a public web page (about 3.20 dollars for 40 very long pages). Then improve the instructions for Haiku and compare again, or compare models of other companies.

## 2026-12-30: How importance and the rings are worked out
- **Decision:** Importance is 70% pages and 30% links, each compared with the idea that has the most. The score decides the ring. Ideas below a lowest score are left out, and each ring has a largest size. If a ring is full, the ideas with the lowest scores move one ring outward; from the outer ring, they're left out. People are always in the outer ring, with their own largest number. All these numbers are in `config/MindMap.toml`.
- **Options:** Half and half, or pages only; fixed numbers or shares for each ring; show everything.
- **Why:** Jiffy's decisions. Agreement between sources is the stronger sign, and links are few. The limits (0.6, 0.3 and 0.1) and sizes (7, 18, 20 and 10 people) are Claude's first guesses.
- **Revisit if:** Real maps with several pages look wrong. Jiffy also wants to explore later how to measure something as qualitative as importance (see "Future initiatives" in `PLAN.md`).
