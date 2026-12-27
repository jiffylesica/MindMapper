# Progress

## Setup (session 1)
- [x] Repo skeleton, stubs, `pyproject.toml`, `.gitignore`, `.env.example`, `config/MindMap.toml`
- [x] `CLAUDE.md`, `AGENT_GUIDELINES.md`, `PLAN.md`, `DECISIONS.md`, `PROGRESS.md`
- [x] `.claude/settings.json`: approved and saved (walkthrough `00-agent-guardrails.md`)
- [x] CC00, CC01, CC02 lessons written (do CC00 first, then lecture 00, CC01, CC02, lecture 01)
- [x] `README.md` (how to use the project and Claude Code)
- [x] Install tooling: pip + venv, `.venv/` created, packages installed (2026-12-18)

## Sections (tick each explain-back item when you can answer it aloud)
- [x] 00 Orientation: lecture read (explain-back checklist optional)
- [x] 01 Ontology schema: tests green, walkthrough read, schema v1 frozen 2026-12-21 (explain-back checklist optional)
- [ ] 02 LLM client and trace: lecture and test walkthrough read (2026-12-22); at Jiffy's instruction Claude wrote `trace.py` and `llm.py` (all 57 tests pass). Walkthroughs `02-trace.md` and `02-llm.md` read (2026-12-27). Left: first real call once there is an API key
- [ ] 03 Search, fetch, read: lecture, tests and all four files written by Claude at Jiffy's instruction (2026-12-27, 34/34 tests). Left: Jiffy reads the walkthroughs `03-web.md`, `03-fetch.md`, `03-read.md` and `03-search.md`; a public repository page for the `User-Agent`; config values (lecture 03, section 10, step 4); first real visit to Wikipedia
- [ ] 04 Extraction: lecture read; `extract.py` written by Claude at Jiffy's instruction (2026-12-27, 19/19 tests). Left: Jiffy reads walkthrough `04-extract.md`; try the instructions on a real page once there is an API key, and judge the result by hand (lecture 04, part 5)
- [ ] 05 Verify and merge: lecture, tests and code written by Claude (2026-12-27, 50/50 tests). Left: Jiffy reads the lecture and the walkthroughs `05-verify.md`, `05-merge.md` and `05-verify-merge-tests.md`; look at the `rejected` list of the first real page
- [ ] 06 Graph, ranking, rings
- [ ] 07 Viewer
- [ ] 08 Agent loop (first end-to-end run)
- [ ] 09 Answer key and scorecard
- [ ] 10 Agent vs pipeline

## Walkthroughs worked through
- [ ] 00-project-setup · [ ] 01-schema-tests · [ ] 00-agent-guardrails (after settings approved)

## Session log
- 2026-11-22 (session 1): bootstrap. Created skeleton, docs, lectures 00 and 01, schema tests, CC01/CC02. Settings file approved and saved.
- 2026-11-22 (session 1, later): switched examples from rowing to simple everyday ones; fixtures now in `fixtures/toy/` (bicycle theme). Tests still fail at import (35 tests ready).
- 2026-11-22 (session 1, later): added docs/lecture-standard.md; rewrote lectures 00 and 01 to it (exercise answer keys were checked by running them). Re-read both before starting.
- 2026-11-22 (session 1, later): rewrote CC01 and CC02 to the lecture standard.
- 2026-11-22 (session 1, later): added CC00 getting-started lesson; README now explains starting a session in the desktop app or terminal. Start with CC00.
- 2026-12-20: Read lectures 00 and 01. At Jiffy's instruction, Claude wrote `src/MindMap/schema.py` (35/35 tests pass, ruff clean) and `docs/walkthroughs/01-schema.md`. Schema v1 is NOT frozen yet: Jiffy still reads the code, names the rule behind each test aloud, then we log "schema v1 frozen" in `DECISIONS.md`.
- 2026-12-21: at Jiffy's request, added `docs/pydantic-explained.md`, a plain-English Pydantic guide with diagrams (companion to lecture 01; all 16 code examples run and matched their printed output).
- 2026-12-21: made the Pydantic guide's style the teaching standard (`docs/lecture-standard.md`, `CLAUDE.md`); rewrote lecture 02 and walkthrough 02 to match. Next: read lecture 02, then write `trace.py`.
- 2026-12-21: converted the older documents to the same style: lectures 00 and 01, CC00 to CC02, and the four walkthroughs numbered 00 and 01. Code examples, answer keys and quoted code re-checked; Claude Code facts re-checked against current docs. No source, test or settings file changed. Found: no schema test checked that trust tier 7 is *accepted* (fixed, next line). Next is unchanged: read lecture 02, then write `trace.py`.
- 2026-12-21: at Jiffy's request, added `test_lowest_and_highest_trust_tiers_are_accepted` (2 cases). Schema tests: 37 passed. `schema.py` is unchanged and still frozen at v1. Walkthroughs and test counts updated.
- 2026-12-21: fixed two broken flowcharts in lecture 02 (a box was named `call`, a reserved Mermaid word). From Jiffy's questions, expanded walkthrough 02 on `[x] = some_list`, `Callable`, and what an SDK is. No code changed.
- 2026-12-21: at Jiffy's request, rewrote the test groups in walkthrough 02 in much more detail (story, code, slow steps, real failure messages from 32 deliberate mistakes in a scratch copy). Added this format to `docs/lecture-standard.md`. No code or tests changed. Next is unchanged: write `trace.py`.
- 2026-12-21: replaced the shop-and-till picture in walkthrough 02 with texting a paid tutor (Jiffy found the shop hard to relate to). Wording only; no code or tests changed.
- 2026-12-22: at Jiffy's request, added `tests/test_import_rule.py`: only `llm.py` may import `anthropic` (passes now; shown to fail in a scratch copy when the rule is broken). Explained as group 8 in walkthrough 02; lecture 02 section 5.5 corrected. Full suite: 38 passed, 18 waiting for `trace.py` and `llm.py`.
- 2026-12-22: noted a future initiative in `PLAN.md`: reduce context and memory use after the first end-to-end run (§08). Not in v0.
- 2026-12-22: noted a second future initiative in `PLAN.md`: move the diary to a logging service and saved answers to a database before deploying. Not in v0.
- 2026-12-22: at Jiffy's request, lecture 02 (5.2) and walkthrough 02 (group 7) now cover turns, `tool_use`, the tool use loop and the full list of stop reasons. For section 08: `call_llm` must accept `tool_use`, and `LLMResponse` needs a place for tool requests. No code or tests changed.
- 2026-12-22: at Jiffy's request, added `tool_use` to `test_unfinished_answer_fails_loudly_but_is_kept` (now 3 runs, 19 tests in section 02). It catches code that rejects only `max_tokens` and `refusal` by name. In section 08, take `tool_use` out of that test when it becomes a normal reply. Full suite: 38 passed, 19 waiting for `trace.py` and `llm.py`.
- 2026-12-22: at Jiffy's instruction, Claude wrote `write_trace_event`, `call_llm` and `anthropic_send`, with walkthroughs `02-trace.md` and `02-llm.md`. `anthropic_send` was run through the real SDK against a pretend server only: no key exists yet, so no real call has been made and nothing was spent. Not built: a running spend total across calls, and a diary line when a call fails.
- 2026-12-27: Jiffy read `02-trace.md` and `02-llm.md`. Noted a third future initiative in `PLAN.md`: a development agent that checks our cost calculation against current prices. Not in v0; no code changed. Next: lecture 03.
- 2026-12-27: wrote lecture 03, `tests/test_web.py` (33 tests, all failing until the code exists) and walkthrough `03-web-tests.md`. Updated the stubs `search.py`, `fetch.py`, `read.py` (new inputs, Pydantic results) and added the stub `tools/web.py`. The tests were checked against a throwaway solution kept outside the repo: it passes all 33, and 37 deliberate mistakes were all caught. No real website was contacted by app code.
- 2026-12-27: from Jiffy's questions, lecture 03 now covers other success codes, search versus fetch, what Wikimedia's rules say about their API, and six ways to download. Contact details decided (`DECISIONS.md`). No code or tests changed.
- 2026-12-27: Jiffy decided to use Wikipedia's search API under its guidelines and to stay with `httpx` for v0 (`DECISIONS.md`). Checking the guidelines showed that searches need a 5-second wait; lecture 03 updated. Added "Research many more sites" to the future initiatives. No code or tests changed.
- 2026-12-27: at Jiffy's instruction, Claude wrote `tools/web.py` (`make_client`, `polite_get`) and walkthrough `03-web.md`. 59 tests pass; the 31 failing ones wait for `search`, `fetch` and `read`. No real website was contacted.
- 2026-12-27: at Jiffy's request, added `docs/http-and-crawlers-explained.md`, a plain-English guide to HTTP requests and web crawlers (all examples run).
- 2026-12-27: at Jiffy's instruction, Claude wrote `tools/fetch.py` (`allowed_by_robots`, `fetch`) and walkthrough `03-fetch.md`. 78 tests pass; the 12 failing ones wait for `read` and `search`. 14 of 15 deliberate mistakes were caught. The one that wasn't: saving the label before the page. No real website was contacted.
- 2026-12-27: at Jiffy's request, added `test_interrupted_save_leaves_no_label` (promise 26): it catches saving the label before the page. Section 03 now has 34 tests; the whole suite is 79 passed, 12 waiting for `read` and `search`.
- 2026-12-27: at Jiffy's instruction, Claude wrote `tools/read.py` and walkthrough `03-read.md`. 84 tests pass; the 7 failing ones wait for `search`. Noted for section 05: cleaned Wikipedia-like text keeps footnote marks such as `[1]`, very short pages can be split into pieces, and old pages that don't name their encoding can get wrong letters.
- 2026-12-27: at Jiffy's request, added `docs/web-tools-map.md`, a reference diagram of `web.py`, `search.py`, `fetch.py` and `read.py`.
- 2026-12-27: at Jiffy's instruction, Claude wrote `tools/search.py` and walkthrough `03-search.md`. Section 03's code is complete: 91 tests pass in all. The whole chain (search, fetch, read) works against a pretend Wikipedia. Extended `test_same_search_is_replayed`: a different `max_results` must count as a new search. No real website was contacted.
- 2026-12-27: git repository not created yet. Claude's sandbox can't create `.git` here, the GitHub command-line tool isn't installed, and Jiffy can't sign in to GitHub until home. Checked on a scratch copy: no secrets, personal addresses or ignored files would be committed. Next: Jiffy runs `git init` and the first commit; later a public GitHub repository, whose address goes in the `User-Agent`.
- 2026-12-27: wrote lecture 04, `tests/test_extract.py` (19 tests; 18 fail until the code exists) and walkthrough `04-extract-tests.md`. The stub `extract.py` now holds the forms the model fills in, an empty `SYSTEM_PROMPT` and two empty functions. A throwaway solution passes all 19, and 14 deliberate mistakes were all caught. The form follows Anthropic's documented rules but has never been sent to the real API. For section 05: the quotes are not checked yet, and real `Concept`s are built there from the cards that pass.
- 2026-12-27: Jiffy created the local git repository and made the first commit (sections 00 to 03). Not on GitHub yet. Before the first push: switch the commits to a GitHub noreply address if the personal one should stay private.
- 2026-12-27: at Jiffy's request, rewrote lecture 04 as a main file plus five parts and a reference page, and split its tests walkthrough the same way. The tests now use the lecture's sourdough page; what they check hasn't changed. New teaching standard in `docs/lecture-standard.md` and `CLAUDE.md`. Lectures 00 to 03 and their walkthroughs still have the old form.
- 2026-12-27: from Jiffy's questions, lecture 04 part 2 now separates the definition from the excerpt, and part 3 traces each protection against prompt injection to the code and says which exist today. For section 07: show the model's texts as plain text, never as HTML.
- 2026-12-27: Jiffy asked Claude to build section 04 following professional best practice. Wrote `SYSTEM_PROMPT` (checked against Anthropic's prompting guide), `build_request` and `extract`, with walkthrough `04-extract.md` in parts. Two tests made stricter: `spent_usd` must reach `call_llm`, and the reason must be in both diary lines. All 110 tests pass; 16 of 16 deliberate mistakes caught. No real model was called.
- 2026-12-27: Claude is now the primary developer (`CLAUDE.md`, `README.md`, `PLAN.md`, `DECISIONS.md`). Section 05 started: decided how to merge names and to leave `contested` for later. Waiting for Jiffy's decision on keeping the quotes for definitions and people in the final map (a change to the frozen schema). Lecture 05 and its code are not written yet.
- 2026-12-27: Jiffy decided to keep the quotes. Schema v2: `Definition` has a required `excerpt`, and `Person.why_they_matter` is a list of `Claim`s (38 schema tests; section 01 documents updated). Built section 05: `verify.py`, `merge.py`, 50 tests, lecture 05 and three walkthroughs. All 161 tests pass. Of 41 deliberate mistakes, 38 were caught at first; two tests made stricter and one line simplified. No real model's answers have been through it yet. For section 06: `merged.json` can hold the same link twice, once for each source. For section 07: `contested: false` means "nobody judged this", so don't show it as agreement.
