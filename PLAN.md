# MindMapper plan

## Glass-box principles (non-negotiable)
1. **Everything is saved** under `runs/<run_id>/`: raw + cleaned pages, every LLM request/response, every tool call.
2. **Every run has a trace:** append-only `trace.jsonl` (timestamp, step, who decided, what, why, inputs, outputs, cost).
3. **Typed boundaries:** Pydantic objects between stages; wrong shape fails loudly.
4. **Each stage works alone:** plain functions callable from a REPL or test, no agent, no network.
5. **The agent only chooses** which tool next and when to stop. Delete the agent and the pipeline still works.
6. **Hard budgets:** steps, pages, dollars, wall-clock; hitting one stops the run and is traced.
7. **No claim without a source:** (statement, URL, excerpt) triple; excerpt not in the cleaned text → claim dropped. Plain string logic, no LLM.
8. **Determinism where possible:** save every model reply and replay it when the exact same request repeats.

## Architecture
```
topic ─► ORCHESTRATOR (agent loop) ─► TOOLS: search / fetch / read / extract
                                   ─► PIPELINE: verify → merge → graph → rank/rings → explain
                                   ─► OUTPUT: graph.json + MindMap.html + trace.jsonl
```

## Sections
Status: ☐ not started · ◐ in progress · ☑ done

| # | Section | Status |
|---|---|---|
| 00 | Orientation: the whole system | ☑ lecture read |
| 01 | Ontology schema (`schema.py`) | ☑ v1 frozen 2026-12-21; v2 2026-12-27 |
| 02 | Talking to an LLM, keeping receipts (client wrapper, `trace.py`) | ☑ code written, first real call 2026-12-30 |
| 03 | Getting pages from the web (search, fetch, read) | ◐ code written; first page fetched 2026-12-30; `search` not yet used for real |
| 04 | Extraction | ◐ code written; tried on one page with three models; Sonnet 5.6 chosen |
| 05 | Verify and merge | ◐ code written; `verify` tried on one page, `merge` not yet on real pages |
| 06 | Graph, ranking, rings | ◐ code written, 25/25 tests pass; needs several real pages |
| 07 | The viewer (`MindMap.html`) | ☐ |
| 08 | The agent loop (**first end-to-end run: the milestone that matters most**) | ☐ |
| 09 | Answer key and scorecard | ☐ |
| 10 | Agent vs pipeline, and what's next | ☐ |

## Claude Code craft track (parallel; trim first if short on time; keep CC01, CC02, CC05, CC06 at minimum)
| # | Lesson | Introduced at | Status |
|---|---|---|---|
| CC00 | Getting started with Claude Code (from zero) | Before everything | ◐ written |
| CC01 | Memory and instructions | Session 1 | ◐ written |
| CC02 | Context is your budget | Session 1 | ◐ written |
| CC03 | Plan before you build | 00–01 | ☐ |
| CC04 | Permissions and sandboxing in depth | 01 | ☐ |
| CC05 | Prompting for Claude Code | 02 | ☐ |
| CC06 | Test-driven work with an agent | 02–03 | ☐ |
| CC07 | Git with an agent | 03 | ☐ |
| CC08 | Slash commands and skills | 04 | ☐ |
| CC09 | Hooks | 05 | ☐ |
| CC10 | Subagents and context isolation | 06 | ☐ |
| CC11 | MCP and external tools (may be cut) | 07 | ☐ |
| CC12 | Reading the agent's work | 08 | ☐ |
| CC13 | Cost, speed, model choice | 08 | ☐ |
| CC14 | Headless mode and automation | 10 | ☐ |
| CC15 | Keyboard and interface power moves | any | ☐ |

## Cut list (not in v0)
Fine-tuning · LangGraph port · embeddings-based merging beyond §05 · deployment/Docker/hosting · multi-agent specialists (decided in §10) · semiotics stress test · Intertextual MindMap.

## Future initiatives (after the first end-to-end run in §08; not in v0)
- **Use less context and memory** (requested by Jiffy, 2026-12-22). Measure first: use `usage` in the saved replies and the costs in `trace.jsonl` to find which step sends the most tokens. Then consider, one at a time: sending only the relevant parts of a page; keeping short summaries in the agent's working memory with full results on disk; prompt caching; a smaller model for simple steps. Check quality against the §09 answer key after each change, so savings don't quietly lose concepts. Discuss in §10.
- **Move run records off the local disk, especially before deploying** (requested by Jiffy, 2026-12-22). Local files under `runs/` are fine for v0, but shouldn't pile up forever or live only on one machine.
  - *Diary (`trace.jsonl`):* could go to a logging service (Azure, Splunk or similar).
  - *Saved answers (`llm/`) and saved pages:* could go in a database or file storage.
  - *Decide then:* how long to keep records, what to delete, who can read them, and the cost. Measure the real size of `runs/` first.
  - *Must still hold:* every run can be explained and replayed (principles 1, 2 and 8). A logging service may delete old entries or drop some, so check that before relying on it as the only copy.
  - *Keep it easy:* only `write_trace_event` writes the diary and only `call_llm` reads and writes saved answers, so the storage can change in those two places.
- **A development agent that keeps our cost calculation correct** (requested by Jiffy, 2026-12-27). It works on this repo and is not part of the MindMapper app. Its only job is to check that the cost worked out in `call_llm` still matches the provider's current pricing. A Claude Code subagent, taught with CC10.
  - *Why:* replies contain token counts but no price, so we calculate the cost ourselves. That can go wrong in two ways: (1) the prices we pass in are out of date; (2) we start using a feature that is priced differently (such as prompt caching), which the formula ignores.
  - *What it does:* reads the official pricing page, compares it with the prices in our config and the formula in `call_llm`, and reports each difference with a link and the date checked.
  - *It proposes, Jiffy approves:* a misread price would quietly weaken the budget limit, so it should not change prices or the formula by itself.
  - *Needed first:* prices stored in `config/MindMap.toml` with a "last checked" date (there are none yet).
  - *Helpful without an agent:* a plain code check that stops if a reply reports a kind of usage the formula doesn't cover (catches problem 2 straight away), and comparing the diary's total with the provider's Cost page (catches both, but later).
- **Research many more sites** (requested by Jiffy, 2026-12-27). v0 reads Wikipedia only, one page at a time with `httpx`. Later, `search` and `fetch` must cover many kinds of sources.
  - *Finding pages:* add a web search provider. This matters most, because Wikipedia's search only finds Wikipedia pages. Compared in lecture 03, section 6.
  - *Downloading:* visit several different sites at once, still politely at each one. Try async `httpx` first, then Scrapy or Crawlee for hundreds of pages.
  - *Harder pages:* PDFs, and pages that need JavaScript (a real browser).
  - *Rules per site:* trust tier, source type, waiting time, and terms and licence. The allowlist needs a new design, since a web search can return any site.
  - *`robots.txt`:* replace Python's reader, which misses wildcard rules, for example with Protego.
  - *Decide with evidence:* use the diary to see whether time goes on waiting, downloading or the model.
- **Smarter merging** (decided with Jiffy, 2026-12-27). v0 merges concepts by name and stated aliases only, and never sets `contested`.
  - *Embeddings:* find concepts that mean the same but share no name. Needs a new dependency or service, and a way to explain each merge.
  - *Contested concepts:* have a model compare definitions and quote the parts that clash.
- **Cheaper by keeping text ready (prompt caching)** (raised by Jiffy, 2026-12-30). Pays off when the same long text is sent again within minutes. For reading different pages, only our instructions repeat (about 1,700 of 32,000 tokens on a long page), so it saves a few percent. In the agent loop (§08), the whole conversation is sent again at each step, and there it can save much more. *Needed first:* the cost formula must count cached tokens at their own prices.
- **A public web page** (Jiffy's goal, stated 2026-12-30; deployment itself is not in v0). What it means for the costs:
  - *Same model in development and in use,* so nothing that depends on one computer.
  - *Share the work:* saved results can be used again when several people ask about the same topic. Decide how old a result may be.
  - *Limits:* maps per person and spending per day. A public page without them can be used to spend our credit.
  - *Open models in the cloud:* possible, per token or on a rented machine. A rented machine is billed by the hour, also when idle, so it only pays off with steady use.
- **A richer idea of importance** (raised by Jiffy, 2026-12-30). v0 counts pages and links. How do you measure something qualitative? To explore:
  - *Other signs:* how much a source is trusted, whether other ideas depend on this one, how central a page treats it, what a model or a person thinks.
  - *Other ways to count links:* PageRank and similar measures.
  - *Judge it:* compare with the rings in the §09 answer key. Without that, we'd only be guessing which formula is better.

## Lecture format
See `docs/lecture-standard.md`: a short main file plus a folder of parts, each part answering one question.

## v0 definition of done
See BOOTSTRAP.md §8.
