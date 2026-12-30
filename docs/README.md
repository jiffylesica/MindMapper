# Reading guide

Everything here is in reading order. Go from top to bottom, and you'll never meet something that a later document explains.

**How it's organised**

- **A lecture** explains the ideas of one section. Read it first.
- **A walkthrough** explains real code or tests, line by line. Read it after its lecture. The code comes first, then its tests.
- Every one of them is a folder. **Start with `0-overview.md`**, then take the numbered parts, if there are any.
- Under each title, you'll find links to what comes before and after.

If you're short on time, read the lecture and the code walkthroughs, and leave the ones about tests for later.

## Section 00: Orientation

| Read | What it explains |
|---|---|
| [Lecture 00](lectures/00-orientation/0-overview.md) | The whole system, and why it's built this way |
| [Walkthrough 01](walkthroughs/01-project-setup/0-overview.md) | The project's settings files |
| [Walkthrough 02](walkthroughs/02-agent-guardrails/0-overview.md) | What Claude Code may and may not do here |

## Section 01: The shapes of our data

| Read | What it explains |
|---|---|
| [Lecture 01](lectures/01-ontology-schema/0-overview.md) | Why every piece of data gets a fixed shape |
| [Walkthrough 03](walkthroughs/03-schema/0-overview.md) | `schema.py` |
| [Walkthrough 04](walkthroughs/04-schema-tests/0-overview.md) | Its tests, and the example data |

*Extra help:* [Pydantic, explained simply](pydantic-explained.md).

## Section 02: Asking a model, and keeping receipts

| Read | What it explains |
|---|---|
| [Lecture 02](lectures/02-llm-client-and-trace/0-overview.md) | How to ask a model, save the answer and count the cost |
| [Walkthrough 05](walkthroughs/05-trace/0-overview.md) | `trace.py`, the diary |
| [Walkthrough 06](walkthroughs/06-llm/0-overview.md) | `llm.py`, the only way to a model |
| [Walkthrough 07](walkthroughs/07-llm-tests/0-overview.md) | The tests for both |

## Section 03: Getting pages from the web

| Read | What it explains |
|---|---|
| [Lecture 03](lectures/03-getting-pages/0-overview.md) | How to find and download pages politely |
| [Walkthrough 08](walkthroughs/08-web/0-overview.md) | `web.py`, good manners on the web |
| [Walkthrough 09](walkthroughs/09-fetch/0-overview.md) | `fetch.py`, downloading a page |
| [Walkthrough 10](walkthroughs/10-read/0-overview.md) | `read.py`, turning a page into clean text |
| [Walkthrough 11](walkthroughs/11-search/0-overview.md) | `search.py`, finding pages |
| [Walkthrough 12](walkthroughs/12-web-tests/0-overview.md) | The tests for all four |

*Extra help:* [HTTP and web crawlers, explained simply](http-and-crawlers-explained.md), and [a map of the four files](web-tools-map.md).

## Section 04: Extraction

| Read | What it explains |
|---|---|
| [Lecture 04](lectures/04-extraction/0-overview.md) | How a model turns sentences into concepts, people and links |
| [Walkthrough 13](walkthroughs/13-extract/0-overview.md) | `extract.py`, and our instructions to the model |
| [Walkthrough 14](walkthroughs/14-extract-tests/0-overview.md) | Its tests |

## Section 05: Verify and merge

| Read | What it explains |
|---|---|
| [Lecture 05](lectures/05-verify-and-merge/0-overview.md) | How to check the findings, and combine several pages |
| [Walkthrough 15](walkthroughs/15-verify/0-overview.md) | `verify.py`, checking every quote |
| [Walkthrough 16](walkthroughs/16-merge/0-overview.md) | `merge.py`, joining what belongs together |
| [Walkthrough 17](walkthroughs/17-verify-merge-tests/0-overview.md) | The tests for both |
| [Walkthrough 18](walkthroughs/18-first-page/0-overview.md) | The first real page: `config.py` and `one_page.py` |
| [Walkthrough 19](walkthroughs/19-model-choice/0-overview.md) | Choosing a model, and what it costs |

## Section 06: From a list to a map

| Read | What it explains |
|---|---|
| [Lecture 06](lectures/06-graph-and-rings/0-overview.md) | How to work out what's important, and where it goes on the map |
| [Walkthrough 20](walkthroughs/20-graph/0-overview.md) | `graph.py`, dots and lines |
| [Walkthrough 21](walkthroughs/21-rank/0-overview.md) | `rank.py`, scores and rings |
| [Walkthrough 22](walkthroughs/22-graph-and-rank-tests/0-overview.md) | The tests for both |

## About Claude Code itself

These lessons are separate from the sections above. If Claude Code is new to you, start with CC00. The others can be read at any time, in this order.

| Read | What it explains |
|---|---|
| [CC00](lectures/cc/CC00-getting-started.md) | Getting started, from zero |
| [CC01](lectures/cc/CC01-memory-and-instructions.md) | Memory and instructions |
| [CC02](lectures/cc/CC02-context-is-your-budget.md) | Why the length of a conversation matters |

## For whoever writes these documents

[The lecture standard](lecture-standard.md) has the rules for writing them, and for numbering them.
