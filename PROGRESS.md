# Where we are

*Updated 2026-12-30.*

**In one sentence:** sections 01 to 05 of 10 are built and work on one real Wikipedia page, and we're now choosing a model that's good enough and cheap enough. Everything is in `main` on GitHub.

## Next

1. **You:** say if there's more to reorganise.
2. **You:** make the two paid runs on Smart grid, with Haiku and Sonnet (about 10 cents together). The command is below.
3. **Claude:** shows you the three results as A, B and C, without the names of the models.
4. **Together:** choose the model for reading pages, and decide if our instructions need a change. Try a second page before changing them.
5. **Together:** section 06. Claude brings the design decisions first: how to score importance, and where the rings begin and end.

The command for step 2, in your own terminal, in the project folder:

```bash
( set -a; source .env; set +a; for m in claude-haiku-5-5 claude-sonnet-5-6; do .venv/bin/python -W ignore -m MindMap.one_page "https://en.wikipedia.org/wiki/Smart_grid" --topic "AI in energy" --ask-model --model $m > /dev/null && echo "$m is done"; done )
```

## What's built

| Section | Code | Tried for real? |
|---|---|---|
| 00 Orientation | Nothing to build | |
| 01 Shapes of the data | Done, version 2 | Yes |
| 02 Asking a model | Done | Yes, one paid question |
| 03 Getting pages | Done | `fetch` and `read` yes, `search` not yet |
| 04 Extraction | Done | Yes, on one page |
| 05 Verify and merge | Done | `verify` yes, `merge` not yet (it needs two pages) |
| 06 Graph, ranking, rings | **Next** | |
| 07 The viewer | Not started | |
| 08 The agent (first run from start to finish) | Not started | |
| 09 Answer key and scorecard | Not started | |
| 10 Agent or fixed steps? | Not started | |

All 186 tests pass. Spent so far: 0.21 dollars of the 1 dollar limit for the first page.

## Your reading

The order is in [the reading guide](docs/README.md). Tell Claude when you've read something, or tick it here.

- [x] Lectures 00 to 04
- [x] Walkthroughs 03 (`schema.py`), 05 (`trace.py`), 06 (`llm.py`) and 07 (their tests)
- [ ] Walkthroughs 08 to 11: getting pages. **Start here**
- [ ] Walkthrough 13: extraction
- [ ] Lecture 05
- [ ] Walkthroughs 15 and 16: verify and merge
- [ ] Walkthroughs 18 and 19: the first real page, and choosing a model
- [ ] Can wait: 01 and 02 (setup and guardrails), and the ones about tests: 04, 12, 14 and 17

Claude Code lessons: CC00 to CC02 are written. `PLAN.md` asks for at least CC05 and CC06 as well, which aren't written yet.

## Not to forget

- **Instructions to the model:** on Smart grid, three of seven concepts were named but hardly explained. Judge this on two or three pages.
- **Section 06:** `merged.json` can hold the same link twice, once for each source.
- **Section 07:** show the model's texts as plain text, never as HTML. `contested: false` means that nobody has judged it, so don't show it as agreement.
- **Section 08:** choosing the right pages matters as much as reading them. `call_llm` must learn to accept `tool_use`. The look-ahead for the budget moves from `one_page.py` into `Budget`. Prompt caching could save a lot here, but the cost formula must count it first.

## Where else to look

`PLAN.md` has the whole plan and later ideas. `DECISIONS.md` says what we decided and why. `SESSION_LOG.md` says what happened when.
