# Where we are

*Updated 2026-12-30.*

**In one sentence:** sections 01 to 06 of 10 are built. The next real test is a small map from several pages.

## Start of the next session

Everything up to section 06 is in `main`, also on GitHub. Start a new branch for the next piece of work. (Pushing runs in a Terminal tab, because the sandbox has no GitHub sign-in.)

## Next

1. **Claude:** finds four or five good pages about AI in energy with our own `search` (free), and makes a command that reads several pages and builds one map.
2. **You:** run it, in a terminal where your key is loaded. With Sonnet, about 8 cents for each long page, so 30 to 40 cents. The limit of 1 dollar counts for each run folder.
3. **Together:** look at the first real rings. Are the limits right? Did `merge` join what belongs together?
4. **Together:** section 07, the viewer: the design decisions first.

## What's built

| Section | Code | Tried for real? |
|---|---|---|
| 00 Orientation | Nothing to build | |
| 01 Shapes of the data | Done, version 2 | Yes |
| 02 Asking a model | Done | Yes, three paid questions |
| 03 Getting pages | Done | `fetch` and `read` yes, `search` not yet |
| 04 Extraction | Done | Yes, on one page |
| 05 Verify and merge | Done | `verify` yes, `merge` not yet (it needs two pages) |
| 06 Graph, ranking, rings | Done | Not yet: with one page, the rings mean nothing |
| 07 The viewer | **Next** | |
| 08 The agent (first run from start to finish) | Not started | |
| 09 Answer key and scorecard | Not started | |
| 10 Agent or fixed steps? | Not started | |

All 212 tests pass. Spent so far: 0.30 dollars of the 1 dollar limit for the first page.

## Your reading

The order is in [the reading guide](docs/README.md). Tell Claude when you've read something, or tick it here.

- [x] Lectures 00 to 04
- [x] Walkthroughs 03 (`schema.py`), 05 (`trace.py`), 06 (`llm.py`) and 07 (their tests)
- [ ] Walkthroughs 08 to 11: getting pages. **Start here**
- [ ] Walkthrough 13: extraction
- [ ] Lecture 05
- [ ] Walkthroughs 15 and 16: verify and merge
- [ ] Walkthroughs 18 and 19: the first real page, and choosing a model
- [ ] Lecture 06
- [ ] Walkthroughs 20 and 21: the graph and the rings
- [ ] Can wait: 01 and 02 (setup and guardrails), and the ones about tests: 04, 12, 14, 17 and 22

Claude Code lessons: CC00 to CC02 are written. `PLAN.md` asks for at least CC05 and CC06 as well, which aren't written yet.

## Not to forget

- **Instructions to the model:** on Smart grid, some concepts were named but hardly explained (three of seven with Opus, one of eleven with Sonnet). Judge this on two or three pages.
- **The rings:** the limits (0.6, 0.3, 0.1) and sizes are first guesses. Look at them again with a real map.
- **Section 07:** show the model's texts as plain text, never as HTML. `contested: false` means that nobody has judged it, so don't show it as agreement.
- **Section 08:** choosing the right pages matters as much as reading them. `call_llm` must learn to accept `tool_use`. The look-ahead for the budget moves from `one_page.py` into `Budget`. Prompt caching could save a lot here, but the cost formula must count it first.

## Where else to look

`PLAN.md` has the whole plan and later ideas. `DECISIONS.md` says what we decided and why. `SESSION_LOG.md` says what happened when.
