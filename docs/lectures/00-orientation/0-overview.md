# Lecture 00: Orientation, the whole system

*After this: [Walkthrough 01, project setup](../../walkthroughs/01-project-setup/0-overview.md) · [Reading guide](../../README.md)*

Standard: `docs/lecture-standard.md`. There is no code to write in this lecture. Plan for roughly 2 to 3 hours of reading and note-taking.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a stop or a rejection.

## 1. Where this fits

This is the map of the whole project. Every later section builds one box in this picture:

```mermaid
flowchart TD
    topic["Your topic"]:::input --> agent["<b>Orchestrator</b><br/>chooses what to do next<br/>section 08"]:::work
    agent --> tools["<b>Tools</b><br/>search, fetch, read, extract<br/>sections 03, 04"]:::work
    tools --> pipe["<b>Pipeline</b><br/>verify, merge, graph, rank, explain<br/>sections 05, 06"]:::work
    pipe --> out["<b>The map</b><br/>graph.json, MindMap.html<br/>section 07"]:::good
    base["<b>Used by everything</b><br/>schema 01, model client and trace 02"]:::input -.-> tools
    base -.-> pipe
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

- **What you build:** nothing yet. You learn what each box does and the words later lectures use.
- **Why first:** if you can't point at the box, you won't know why you're building it.

## 2. What you'll be able to explain afterward

1. What the finished product takes in and produces, and what "sourced" means.
2. Each of the seven research steps: its input, its output (with an example), and which file does it.
3. The difference between a **tool**, a **pipeline** stage and an **agent**, and what the agent is allowed to decide.
4. Each of the eight glass-box principles, with a story of what goes wrong without it.
5. How to read a `trace.jsonl` and say what happened in a run and why it stopped.

## 3. The whole idea in one minute

A class is making a wall poster about **bicycles**. The teacher has one strict rule: *for anything on the poster, I may point at it and ask, "Where did you get that?"*

So the class works carefully. Helpers fetch library books. Each fact goes on an **index card**, along with the book's name and the exact sentence copied from it. Someone checks every card against the book, and cards that don't match go in the bin. Duplicates are combined. Only then does anything go on the poster. The team leader decides what to look for next, and someone keeps a diary of it all.

```mermaid
flowchart TD
    books["Books from the library"]:::input --> cards["Write index cards<br/>fact, book, exact sentence"]:::work
    cards --> check{"Is that sentence<br/>really in the book?"}:::work
    check -->|no| bin["Bin the card"]:::bad
    check -->|yes| combine["Combine duplicates,<br/>decide what matters most"]:::work
    combine --> poster["The poster"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**MindMapper is that class.** The poster is the map, and the books are web pages.

| In the classroom | In MindMapper | Section |
|---|---|---|
| The poster | The map (a graph) | 5.1 |
| A library book | A **source** | 5.2 |
| How much we trust each book | A **trust tier** | 5.3 |
| An index card | A **claim** with its **excerpt** | 5.4 |
| The steps from question to poster | The seven research steps | 5.5 |
| The assembly table, always in the same order | The **pipeline** | 5.6 |
| A helper who does one job | A **tool** | 5.7 |
| The team leader | The **agent** | 5.8 |
| Two books that disagree | A **contested** concept | 5.9 |
| Pocket money and a time limit | The **budget** | 5.10 |
| The diary | The **trace** | 5.11 |
| A card with printed boxes to fill in | A **typed boundary** | 5.12 |

**What problem does this solve?** Ask a chatbot to "explain the field of AI in energy" and you get a smooth, confident answer. You can't tell which parts it read, which it guessed and which it left out. It's a poster with no index cards.

So the goal here is **not** a cleverer answer. It is an answer you can **check**.

## 4. Prerequisites and words to know

You need only the Python and web experience you already have. Every new word is explained when it first matters, and listed in section 14.

## 5. Concepts

### 5.1 The map (what the product produces)

**In plain English.** The poster has the main ideas in the middle, supporting ideas around them, and people and recommended reading at the edge. Lines between ideas say how they're related. A newcomer can start in the middle and work outwards.

**The technical term.** The dots are **nodes** and the lines are **edges**. Together they make a **graph**. The agreed list of which kinds of dots and lines are allowed is an **ontology** (lecture 01 goes deeper). A hand-drawn mind map has no such rules. Ours does.

**Worked example.**

```mermaid
flowchart TD
    brake["brake<br/>core"]:::good -->|is part of| bicycle["bicycle<br/>core"]:::good
    wheel["wheel<br/>core"]:::good -->|is part of| bicycle
    chain["chain<br/>inner"]:::work -->|is part of| bicycle
    gear["gear<br/>inner"]:::work -->|is related to| chain
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

(Only here, the colours show rings: green is core and purple is inner.)

| Ring | What goes there | Examples |
|---|---|---|
| **Core** | The ideas you must know | bicycle, wheel, brake |
| **Inner** | Supporting ideas | gear, chain |
| **Outer** | People and recommended reading | "A. Inventor", "Bicycle Repair for Beginners" |

**In this project.** `pipeline/graph.py` and `pipeline/rank.py` build it (section 06). It's saved as `graph.json` and shown in `MindMap.html` (section 07).

### 5.2 Source and provenance

**In plain English.** A source is where a piece of information came from. "Brakes slow a bicycle" is hearsay. "This page, read on this date, says brakes slow a bicycle" is something you can check.

**The technical term.** The paper trail is called **provenance**. A *citation* is the version written for people. Provenance is the structured version a program can check.

**Worked example.** We read a glossary page and record it like this:

| Box | Value |
|---|---|
| title | "Bicycle glossary" |
| url | `https://example.org/glossary/bicycle` (made up) |
| date | 2026-01-05 |
| trust_tier | 3 |
| source_type | glossary |

**In this project.** Section 03 creates a `Source` record for every page read. Without them, the teacher's question has no answer.

### 5.3 Trust tier

**In plain English.** Not every book deserves the same trust. An official handbook counts for more than a stranger's blog. Instead of arguing about each one, we sort *kinds* of sources into numbered levels in advance.

**The technical term.** A **trust tier** is a number from 1 (most trusted) to 7 (least). It depends on what kind of site it is, not on what the page says. The list is in `config/MindMap.toml`:

| Tier | Kind of source |
|---|---|
| 1 | Official, government, university |
| 2 | Wikipedia and Wikidata |
| 3 | Professional-society glossaries |
| 4 | Textbook chapters and lecture notes |
| 5 | General web articles |
| 6 | Scholarly databases |
| 7 | Topic datasets |

**Worked example.** A university page (tier 1) and a hobby blog (tier 5) disagree about brakes. We don't quietly pick one. The map keeps both, shows each tier, and marks the idea as contested (5.9).

**Trap: "tier 1 means correct."** It means *more likely* to be correct. The map still shows the source so you can judge for yourself.

**In this project.** Assigned in `tools/read.py` (section 03). The schema refuses any number outside 1 to 7.

### 5.4 Claim and excerpt: no claim without a source

**In plain English.** An index card has three things on it: the fact, the book, and the exact sentence copied from the book. If the sentence isn't really in the book, the card goes in the bin.

This catches the most dangerous habit of language models: stating something confidently with an invented source.

**The technical term.** The card is a **claim**. The copied sentence is its **excerpt**. Checking whether one piece of text sits inside another is a **substring check**. It is plain text comparison, with no AI.

**Worked example.** The page says: *"Brake: a part that slows or stops the bicycle."*

| Excerpt on the card | Is it in the page, word for word? | Result |
|---|---|---|
| "a part that slows or stops the bicycle" | Yes | Keep |
| "a part that stops the bike quickly" | No | Bin |

The second one means much the same thing. It's still binned, because it isn't a quote.

**Trap: "if the quote is there, the claim must be right."** The check proves that the quote *exists*. It doesn't prove that the quote *supports the fact*. Imagine a card saying "bicycles have two gears", with the real quote "bicycles have two brakes". The quote is on the page, so the card passes, but the fact is wrong. Section 09 measures this harder question.

**In this project.** You will write this check in `pipeline/verify.py` (section 05).

### 5.5 The seven research steps

These are the steps a careful person would take, written down so each one can become a function.

```mermaid
flowchart TD
    s1["1 Plan"]:::work --> s2["2 Gather"]:::work --> s3["3 Read"]:::work --> s4["4 Pull out"]:::work
    s4 --> v{"Verify<br/>is the quote real?"}:::work
    v -->|no| bin["Dropped"]:::bad
    v -->|yes| s5["5 Merge"]:::work --> s6["6 Rank"]:::work --> s7["7 Explain"]:::work --> map["The map"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The output of each step is the input of the next. Let's follow the word "brake" all the way through.

**Step 1: Plan.** Turn the topic into a few searches that ask for *different kinds* of information.
- *Input:* `"bicycles"`
- *Output:* `"parts of a bicycle glossary"`, `"how a bicycle works"`, `"history of the bicycle"`
- *File:* the agent decides in `agent/loop.py` (section 08).
- *Can go wrong:* searches that are too narrow (only one kind of source) or too broad (far too many pages).
- *Principle:* 2, every decision is traced with its reason.

**Step 2: Gather.** Run the searches, choose pages, and download them exactly as they are.
- *Input:* `"parts of a bicycle glossary"`
- *Output:* a list of results, then a saved page such as `raw/001.html`
- *File:* `tools/search.py` and `tools/fetch.py`
- *Can go wrong:* the site doesn't allow automated visits, or blocks you for going too fast.
- *Principle:* 1, everything is saved; and 6, a maximum number of pages.

**Step 3: Read.** Strip away menus and adverts, leaving clean text.
- *Input:* `raw/001.html`
- *Output:* `clean/001.txt`, plus a `Source` record with its trust tier
- *File:* `tools/read.py`
- *Can go wrong:* cleaning removes something real, such as a definition inside a table. Every later step depends on this text, so look at samples.
- *Principle:* 3, the record is checked as it's handed over.

**Step 4: Pull out.** Read the text and write the index cards. This is where a language model does the reading.
- *Input:* `"Brake: a part that slows or stops the bicycle. Most bicycles have two brakes..."`
- *Output:* the concept *brake*, its definition with an excerpt, and the link *brake is part of bicycle*
- *File:* `tools/extract.py`
- *Can go wrong:* the model invents things, or rewords when it should quote.
- *Principle:* 8, every reply is saved so it can be replayed.

**The gate: Verify.** Check each excerpt against the page. This isn't one of the seven steps, but nothing gets past without it.
- *Input:* all the cards. *Output:* only the cards whose quote is real.
- *File:* `pipeline/verify.py`
- *Can go wrong:* being too fussy about capitals or spaces throws away good cards.
- *Principle:* 7, no claim without a source.

**Step 5: Merge.** Different pages use different names for one idea. Combine them, but keep every definition.
- *Input:* cards for "brake", "the brake" and "braking system"
- *Output:* one concept, *brake*, with two other names
- *File:* `pipeline/merge.py`
- *Can go wrong:* joining things that are different. A bicycle *chain* is not a supply *chain*.
- *Principle:* 7, every definition keeps its source.

**Step 6: Rank.** Decide how important each idea is, and so which ring it belongs in.
- *Input:* how many sources mention each idea, and how many links it has
- *Output:* an `importance` from 0 to 1, and a `ring`
- *File:* `pipeline/rank.py`
- *Can go wrong:* popular isn't the same as important. A common word can rank high just for being common.
- *Principle:* 4, it can be tested alone on a small made-up graph.

**Step 7: Explain.** Write a short newcomer's explanation, using *only* the sourced definitions.
- *Input:* the concept *brake* and its definitions
- *Output:* "The brake is what you squeeze to slow down or stop."
- *File:* `pipeline/explain.py`
- *Can go wrong:* it adds a fact that no source gave. If an idea has no sourced definition, it gets no explanation.
- *Principle:* 7 again.

### 5.6 Pipeline

**In plain English.** The assembly table has a fixed order. Each person does one job and passes the result along.

**The technical term.** A **pipeline** is a fixed sequence of functions, where each one's output is the next one's input.

**Worked example.** In a kitchen: `wash → chop → cook → plate`. The person chopping doesn't need to know who washed the carrots. They only need clean carrots. So you can test chopping by itself: hand over some clean carrots and look at what comes back.

**In this project.** `verify → merge → graph → rank → explain`, in `src/MindMap/pipeline/`. Each stage can run alone on a small example, with no internet and no agent (principle 4).

### 5.7 Tool

**In plain English.** A tool is a helper who does one job when asked: "find books about brakes", "fetch that one".

**The technical term.** A **tool** is an ordinary function that a language model is allowed to *ask for*. The model doesn't run it. It says which tool it wants and with what inputs, your program runs it, and the result goes back to the model.

```mermaid
flowchart TD
    m["The model asks:<br/>search 'parts of a bicycle'"]:::input --> p["Your program runs<br/>the search function"]:::work
    p --> r["The result goes<br/>back to the model"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**Worked example.** A kitchen timer is a tool. It does one thing, and it works whether a chef or a child presses the button. Likewise, you can call `search("parts of a bicycle")` yourself, with no agent involved.

**In this project.** There are four: search, fetch, read and extract, in `src/MindMap/tools/`.

### 5.8 Agent and agent loop

**In plain English.** The team leader looks at what's done so far, decides what to do next, and asks a helper to do it. Then they look again. This repeats until the poster is good enough or time runs out. The leader never fetches a book personally.

**The technical term.** An **agent** is a program where a language model chooses the next action. Looking, choosing, acting and looking again is the **agent loop**.

```mermaid
flowchart TD
    look["<b>Look</b><br/>what do we have so far?"]:::input --> budget{"Any budget<br/>left?"}:::work
    budget -->|no| stop["Stop, and say why"]:::bad
    budget -->|yes| decide{"<b>Decide</b><br/>the model chooses"}:::work
    decide -->|good enough| done["Finish"]:::good
    decide -->|need more| act["<b>Act</b><br/>run the chosen tool"]:::work
    act --> look
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**Worked example.** The leader looks: "We have parts, but no people." They ask for a search on bicycle inventors. They look again: "Now we have people too." They stop.

Here are the three ideas side by side:

| | Tool | Pipeline | Agent |
|---|---|---|---|
| In the classroom | A helper | The assembly table | The team leader |
| What it does | One job | Several jobs in a fixed order | Chooses the next job |
| Who decides the order? | Nobody; it's just one job | You, in the code | The model, while running |
| Predictable? | Yes | Yes | Less so |

**Trap: "the agent does the research."** The tools do the work. The agent only chooses. Remove the agent and you still have a working pipeline (principle 5). That's why we build the pipeline first.

**In this project.** `agent/loop.py` (section 08). Section 10 measures whether the agent really beats a fixed order.

### 5.9 Contested concepts

**In plain English.** Sometimes two good books define a word differently. A newcomer should see that, not have one version hidden.

**The technical term.** An idea with two or more *meaningfully different* definitions is **contested**.

**Worked example.** "Gear":

| Source | Definition | It describes |
|---|---|---|
| A | "A toothed wheel that passes pedalling motion along the chain." | A part |
| B | "A setting that decides how far the bicycle moves for each turn of the pedals." | A setting |

Both are right in their own way. We keep both.

**In this project.** `pipeline/merge.py` decides whether definitions really differ (section 05). The schema only insists that a contested concept has at least two.

### 5.10 Budget

**In plain English.** The class gets limited pocket money and must finish by three o'clock. The limits are set *before* starting, so nobody has to argue about them later.

**The technical term.** A **budget** is a set of hard limits, checked before each action. A *timeout* limits only time. Ours limits four things: steps, pages, dollars and seconds.

**Worked example.** The limit is one page. The agent has read one and wants another. The answer is no, the run stops, and the diary says `stopped_by: budget:max_pages`. Later, when you wonder why the map has no people, you'll know.

**In this project.** The numbers are in `config/MindMap.toml`, and `agent/budget.py` enforces them (section 08). `max_usd` is `0.0`, so no money can be spent until you change it.

### 5.11 Trace

**In plain English.** The diary records every decision: who made it, why, and what happened.

**The technical term.** The **trace** is a file called `trace.jsonl`. It holds one JSON object per line and is **append-only**: lines are added, never changed. Ordinary *logging* is usually loose text. A trace is structured, so a program can read it too.

**Worked example.** One line, laid out as a table:

| Box | Value |
|---|---|
| step | 2 |
| who | agent |
| decision | call fetch |
| why | "glossary is tier 3 and defines parts" |
| output | saved as `raw/001.html` |
| cost_usd | 0.0 |

(This is a simplified version. The exact keys are fixed in lecture 02.)

**In this project.** `trace.py` (section 02). When you ask "why is X missing from the map?", this is where you look.

### 5.12 Typed boundary

**In plain English.** The index cards have printed boxes. If someone writes "banana" in the date box, the card is refused right there, at the desk, not discovered when the poster is on the wall.

**The technical term.** A **boundary** is the place where one stage hands data to the next. Checking the data's shape there is **validation**. Ours is done by **Pydantic** (`docs/pydantic-explained.md`).

**Worked example.** A buggy reader sets `trust_tier=9`. Without a check, that 9 travels through three stages and puts something in the wrong ring. With one, you get an error at once, naming the box.

**In this project.** `schema.py` (section 01) describes the cards for every stage.

### 5.13 The glass-box principles

A black box hides how it works. A glass box lets you see inside. These eight rules keep ours glass, and they are not negotiable.

| # | Principle | In plain English | Without it |
|---|---|---|---|
| 1 | Everything is saved | Every page, question and answer goes to disk under `runs/<run_id>/` | You can't re-check a fact next week |
| 2 | Every run has a trace | One diary of who, what and why | "Why did it skip brakes?" has no answer |
| 3 | Typed boundaries | Data is checked at each handover | A typo travels three stages before anything breaks |
| 4 | Each stage works alone | Run any stage on sample data, offline | Finding any bug needs a full run |
| 5 | The agent only chooses | Tools do the work | The agent becomes a black box |
| 6 | Hard budgets | Limits on steps, pages, dollars, seconds | A run in circles burns money |
| 7 | No claim without a source | The quote must be on the page | Invented facts with fake sources |
| 8 | Determinism where possible | Saved replies are replayed | Two runs can't be compared |

*Determinism* means "the same input gives the same output".

### 5.14 The project lifecycle: where we are

**In plain English.** Most AI projects go through the same stages: decide what you want, design the data, build the parts, join them up, measure the result, improve.

**The technical term.** This is the **AI project lifecycle**. What sets it apart from ordinary software is **evaluation**. AI output is uncertain, so measuring how good it is becomes a stage of its own.

**Worked example.** Here is the lifecycle, matched to our sections:

```mermaid
flowchart TD
    a["Decide<br/>00"]:::good --> b["Design the data<br/>01"]:::good --> c["Build the parts<br/>02 to 07"]:::work --> d["Join them up<br/>08"]:::input --> e["Measure<br/>09"]:::input --> f["Improve<br/>10"]:::input
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

(Only here: green is done, purple is where we are, blue is still to come, as of 2026-12-21.)

**In this project.** Section 08 is the milestone that matters most: the first complete run from topic to map.

## 6. How the pros do it: design options

There are three ways to get from a topic to a map:

| Option | Good | Bad |
|---|---|---|
| **1. One big prompt** to a model that can browse | Fast and tempting | You can't check what it read. Breaks principles 1, 2 and 7 |
| **2. A fixed pipeline,** no agent | Predictable, easy to test | Can't adapt. If the first search finds no people, it won't look again |
| **3. A pipeline plus an agent** that chooses tools | Adapts, and can still be checked | More parts to build and trace |

**Our choice:** build option 2 first (sections 01 to 07), add the agent (section 08), then measure whether it was worth it (section 10). Several specialist agents, or a framework such as LangGraph, are on the cut list for now.

## 7. The spec

There's no code in this section. What you take away:

1. Your own notes on the ideas above.
2. The explain-back list (section 13), ticked in `PROGRESS.md` for items you can answer aloud.

## 8. Predict first (optional)

*Optional. Skip freely, or just ask in chat.*
Write your answers down before reading the answer key (section 16).
1. If you deleted the agent but kept all tools and the pipeline, what could the app still do, and what could it no longer do?
2. A model returns a claim with an excerpt that is not in the page text. Which stage catches it, and does that stage use an AI model?
3. Name one place where a run might silently spend money, and which principle and which config value limits it.
4. Which stage would you test first with no internet, and what kind of data would you feed it?
5. Two pages define "gear" differently. What does the final map show, and why not just pick one?

## 9. Optional exercises

*Optional. Skip freely. The lecture, your own notes, follow-up questions in chat, and building are the main path. Do these only if you want extra practice.*

### Exercise 1: Hand-run the seven steps
- **Practises:** 5.2 source, 5.3 trust tier, 5.4 claim, 5.5 the seven steps, 5.9 contested.
- **Time and tools:** 60 to 75 minutes. A web browser and any text editor.
- **Goal:** run the research process by hand on a small topic so you feel where each step is easy or hard.
- **Worked example first (topic: "kettles"; yours will be bigger).**

| Step | What I did | Result |
|---|---|---|
| 1 Plan | Wrote 3 searches | "how does an electric kettle work", "kettle glossary parts", "history of the kettle" |
| 2 Gather | Ran them; opened 2 pages of different kinds | Page 1: an encyclopedia article (tier 2); Page 2: a manufacturer's how-it-works page (tier 5) |
| 3 Read | Copied the useful paragraph of each into `kettle1.txt`, `kettle2.txt`, with URL and date at the top | 2 clean text files |
| 4 Pull out | Found 3 concepts. One: **thermostat**, definition "a switch that turns the kettle off when the water boils", excerpt copied exactly from `kettle1.txt` | 3 concepts, each with definition and excerpt |
| 5 Merge | Page 2 calls it the "automatic cut-off" | Same idea → one concept, `other_names: ["automatic cut-off"]` |
| 6 Rank | thermostat mentioned on 2 pages, heating element on 2, lid on 1 | thermostat and heating element rank above lid |
| 7 Explain | One-sentence version of thermostat using only my recorded definition | "The thermostat is the part that switches the kettle off when the water is hot." |

- **Your task:**
  1. Choose a topic you know a little about (bicycles is fine). Write 3 search queries that ask for *different kinds* of information (definitions, how it works, history or people).
  2. Run the searches. Open **two** pages from different kinds of sites (for example an encyclopedia and a company or club site). Decide each page's trust tier using the list in section 5.3.
  3. For each page, make a text file with the URL and today's date at the top, then paste in 150 to 300 words of the useful text. This is your "clean text".
  4. From the two files pick **5 concepts**. For each write: the name, a one-sentence definition, and the **excerpt**: a phrase you copy *exactly* (use copy and paste) from the file. Also find **1 link** between two concepts and label it with one of the four types: is a kind of, is part of, is used for, is related to.
  5. Merge: do any two of your names refer to the same thing? Write the combined entry. Do the two pages define anything differently? If so, that concept is contested; write both definitions side by side.
  6. Rank: for each concept count how many of your two pages mention it. Put the highest first.
  7. Explain: for your top 2 concepts write one plain-English sentence using **only** your recorded definition.
- **What "done" looks like:** a table like the worked example with all seven rows, plus 5 concept rows each having an excerpt that you can find by pressing Ctrl+F (or Cmd+F) in your own text file.
- **Stuck?** Rung 1: *Which of the seven steps did you hesitate at? Write that step name down; that hesitation is the real lesson.* Rung 2: if you can't find an exact excerpt, you probably summarised instead of copying. Copy a whole short sentence and shorten nothing.

### Exercise 2: Which claims survive the check?
- **Practises:** 5.4 claim and excerpt (and 5.3 trust tier).
- **Time and tools:** 25 minutes. Pen and paper, or a text file. No web.
- **Goal:** do by hand what `verify.py` will do, and notice what it can and cannot catch.
- **Worked example first.** Page text: "A kettle boils water. Most kettles switch off automatically." Claim: *Kettles switch off automatically*, excerpt "switch off automatically". Is "switch off automatically" inside the page text, character for character? Yes → **keep**. Another claim: excerpt "turn off by themselves". Not in the text → **drop**, even if the idea is true.
- **Your task:** below are three invented pages and six candidate claims. For each claim: (a) search the named page for the excerpt exactly as written, (b) write KEEP or DROP, (c) write one sentence of reason, (d) note anything the check would *not* catch.

**Page A** (`https://example.org/glossary`, glossary, tier 3):
> Brake: a part that slows or stops the bicycle. Most bicycles have two brakes, one for each wheel. Gear: a setting that changes how far the bicycle travels for each turn of the pedals. Chain: a loop of metal links that carries pedalling force to the rear wheel.

**Page B** (`https://example.org/encyclopedia`, encyclopedia, tier 2):
> The bicycle was developed in the 19th century. A bicycle has two wheels, a frame, handlebars and pedals. Some riders prefer many gears, while others prefer a single gear.

**Page C** (`https://example.org/blog`, blog, tier 5):
> I think the best bicycle brake is the disc brake. Disc brakes work well in rain.

| # | Statement | Page | Excerpt |
|---|---|---|---|
| 1 | A brake slows or stops a bicycle. | A | "a part that slows or stops the bicycle" |
| 2 | A chain carries force to the rear wheel. | A | "carries pedalling force to the back wheel" |
| 3 | A bicycle has two wheels. | B | "a bicycle has two wheels" |
| 4 | Bicycles were invented in the 19th century. | B | "was developed in the 19th century" |
| 5 | Disc brakes are the best brakes. | C | "the best bicycle brake is the disc brake" |
| 6 | Most bicycles have two gears. | A | "Most bicycles have two brakes" |

- **What "done" looks like:** six rows, each with KEEP/DROP, a reason, and a note. Compare with the key in section 16.
- **Stuck?** Rung 1: *Is the excerpt, as written, a continuous piece of the page? Compare word by word.* Rung 2: capital letters count as different characters unless you decide otherwise; make a decision for claim 3 and say why.

### Exercise 3: Assign the rings
- **Practises:** 5.1 the map, 5.5 step 6 (rank), 5.9.
- **Time and tools:** 25 minutes. Paper or a spreadsheet.
- **Goal:** apply a simple ranking rule and then critique it.
- **Worked example first (topic "kitchens").** Rule: score = sources + connections. Items: *stove* (4 sources, 3 connections → 7), *sink* (3, 2 → 5), *whisk* (1, 1 → 2). Take the top 1 as core, the rest inner. Result: stove core; sink and whisk inner. Question: is a whisk really less central than a sink to "kitchens"? Maybe not for baking. The rule only counts mentions and links.
- **Your task:** five invented pages were read. The table shows, for each item, how many of the 5 pages mention it and how many links to other concepts it has.

| Item | Kind | Pages mentioning (of 5) | Links to other concepts |
|---|---|---|---|
| wheel | concept | 5 | 6 |
| frame | concept | 5 | 5 |
| pedal | concept | 5 | 4 |
| gear | concept | 4 | 4 |
| brake | concept | 4 | 3 |
| handlebar | concept | 4 | 3 |
| chain | concept | 3 | 3 |
| tyre | concept | 3 | 2 |
| derailleur | concept | 2 | 2 |
| saddle | concept | 2 | 1 |
| "A. Inventor" | person | 2 | 1 |
| "Bicycle Repair for Beginners" | landmark work | 3 | 0 |

  1. Rule: people and landmark works always go in the **outer** ring. For concepts, score = pages + links. The **3 highest-scoring concepts are core; all other concepts are inner**.
  2. Compute each concept's score and write the ring for every row.
  3. Answer: (a) Where did "brake" land? Do you agree with that? (b) Name a number in this table that comes from step 5 (merge) and one that comes from the graph. (c) Name one way the rule could mislead on a real topic.
- **What "done" looks like:** a 12-row table with score and ring, and three written answers. Compare with section 16.
- **Stuck?** Rung 1: *Which rows does the rule send to outer before you do any arithmetic?* Rung 2: do the arithmetic on concepts only, sort high to low, and draw a line after the third.

### Exercise 4: Read a trace
- **Practises:** 5.8 agent, 5.10 budget, 5.11 trace, 5.13 principles.
- **Time and tools:** 25 minutes. Paper.
- **Goal:** explain a run from its log alone.
- **Worked example first.** Line: `{"step": 1, "who": "agent", "decision": "call search", "why": "no pages yet", "input": {"query": "how does a kettle work"}, "output": {"results": 5}, "cost_usd": 0.002}`. Reading: step 1, the agent chose to run a search because it had nothing yet; it got 5 results and spent $0.002.
- **Your task:** read this made-up run, with `max_pages = 1`, and answer the questions.

```
{"step":1,"who":"agent","decision":"call search","why":"No pages yet; need sources on bicycle parts","input":{"query":"parts of a bicycle glossary"},"output":{"results":5},"cost_usd":0.002}
{"step":2,"who":"agent","decision":"call fetch","why":"The glossary is a tier 3 source and defines parts","input":{"url":"https://example.org/glossary"},"output":{"saved":"raw/001.html"},"cost_usd":0.0}
{"step":3,"who":"agent","decision":"call read","why":"Need clean text from the saved page","input":{"path":"raw/001.html"},"output":{"chars":2100,"trust_tier":3},"cost_usd":0.0}
{"step":4,"who":"agent","decision":"call extract","why":"Pull concepts from the clean text","input":{"path":"clean/001.txt"},"output":{"concepts":6,"people":0},"cost_usd":0.010}
{"step":5,"who":"agent","decision":"call search","why":"No people found yet; the outer ring is empty","input":{"query":"bicycle inventors history"},"output":{"results":5},"cost_usd":0.002}
{"step":6,"who":"budget","decision":"stop","why":"max_pages reached (1 of 1) before fetching another page","input":{},"output":{"stopped_by":"budget:max_pages"},"cost_usd":0.0}
```
  1. How many tool calls were made, and which tools?
  2. Which line shows the agent noticing something was missing, and what was missing?
  3. What was the total cost?
  4. Who decided to stop: the agent or something else? Is the map "finished" or "cut off"? What will it be missing?
  5. This trace is meant to let you replay the run. Name one thing that, according to the principles, should *also* be saved but isn't visible here.
- **What "done" looks like:** five written answers. Compare with section 16.
- **Stuck?** Rung 1: *Read only the `who` and `decision` fields first; what is the story?* Rung 2: for question 5, check principle 1's wording.

### Exercise 5: Draw the system from memory
- **Practises:** the whole lecture.
- **Time and tools:** 20 minutes. Blank paper, no notes until the end.
- **Goal:** prove you can reproduce the architecture, not just recognise it.
- **Worked example first.** For a toy "coffee shop" system: *order → barista (chooses next action) → tools (grinder, kettle) → assembly (pour, lid) → cup*. Each box has one sentence: what goes in, what comes out.
- **Your task:**
  1. Without looking, draw the MindMapper: topic, orchestrator, four tools, five pipeline stages, three outputs.
  2. Under each box write one sentence: input, output.
  3. Mark with a star the one box that is allowed to use a language model for *deciding* (answer: orchestrator) and circle the box that uses one for *reading text* (answer: extract; and in section 04 you'll look at its limits).
  4. Now compare with section 1 of this lecture. Correct in a different colour.
- **What "done" looks like:** a labelled diagram with all boxes and one-sentence descriptions; the corrections show what you didn't yet know.
- **Stuck?** Rung 1: *What is the very first thing that happens to the topic?* Rung 2: use the seven steps as a spine and see which box each belongs to.

## 10. Apply to the MindMap
Nothing to run. A short tour of the repo:
1. Open `PLAN.md` and find the section that builds each box in the diagram in section 1.
2. Open each stub in `src/MindMap/` and read its docstring. Match it to a step in section 5.5. Note any step with no file (answer: Plan lives in `agent/loop.py`; Verify has its own stub).
3. Open `config/MindMap.toml`. Find the budget values and the allowed sites. Why is `max_usd` `0.0`?

## 11. Hint ladder (rungs 1 and 2)
Rungs 3 and 4 come in conversation. Each exercise already carries its own rungs; for general stuck-ness:
- **Rung 1 (question):** What is the input of the step you're on, and what exactly should come out?
- **Rung 2 (nudge):** Go back to the "Worked example" of the concept in section 5 and copy its shape using your own values.

## 12. Pitfalls
- **Treating "agent" as mysterious.** If you can't point to the loop, the decision and the trace line, it's a black box. Re-read 5.8.
- **Assuming exact quotes are easy.** The design looks obvious until you have to find a word-for-word quote yourself. Optional exercise 1 lets you feel this.
- **Thinking the pipeline is plumbing.** Verify and merge decide quality.
- **Mixing up "excerpt exists" and "claim is supported".** See exercise 2, claim 6.
- **Believing a tier is a truth label.** See 5.3.

## 13. Explain-back checklist
Answer aloud, then tick in `PROGRESS.md`.
- [ ] What goes into the product and what comes out? What does "sourced" mean?
- [ ] For each of the seven steps: input, output with an example, file.
- [ ] What is the difference between a tool, a pipeline stage and an agent?
- [ ] What exactly does the agent decide, and what does it never do?
- [ ] Why is the excerpt check plain code and not an AI?
- [ ] What does the excerpt check prove and not prove?
- [ ] All eight principles, each with a "without it" story.
- [ ] What is a budget, and where would you see in the trace that one was hit?
- [ ] What would break the promise "you can replay a run from its trace", and how would you notice?
- [ ] Why is the answer key built after the first end-to-end run?

## 14. Cheat sheet and glossary

| If you wonder... | Look at |
|---|---|
| Where did this fact come from? | Its claim: source URL and excerpt |
| Why did the run do that? | `trace.jsonl` |
| Why did the run stop? | The last trace line |
| What may the app spend or visit? | `config/MindMap.toml` |
| What shape must a record have? | `schema.py` |
| Who chooses the next step? | The agent, and only that |
| Who does the work? | Tools and pipeline stages |

- **Agent:** a loop in which a language model chooses the next tool.
- **Agent loop:** observe, decide, act, repeat, until a stop rule.
- **Append-only:** a file you only add to, never edit.
- **Budget:** hard limits on steps, pages, dollars and seconds.
- **Claim:** a (statement, source URL, excerpt) triple.
- **Contested:** a concept with meaningfully different definitions, all kept.
- **Edge / node:** a line / a dot in a graph.
- **Excerpt:** a verbatim quote from the page supporting a claim.
- **Graph:** nodes joined by edges.
- **Glass box:** a system whose internals you can inspect.
- **JSON Lines (JSONL):** one JSON object per line.
- **Ontology:** the agreed list of kinds of nodes and edges (lecture 01).
- **Pipeline:** fixed sequence of functions, each feeding the next.
- **Provenance:** the record of where data came from and when.
- **Ring:** core, inner or outer position on the map.
- **Schema:** the code description of what valid data looks like.
- **Source:** a page or record information was taken from.
- **Tool:** an ordinary function an agent may request.
- **Trace:** the append-only log of a run.
- **Trust tier:** 1 to 7 rating by the kind of site.
- **Typed boundary:** validation where one stage hands data to the next.

## 15. Further reading
All links returned HTTP 200 when checked on 2026-11-22; I did not read their full contents, so treat them as starting points.
- Anthropic, tool use overview: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- Anthropic, "Building effective agents": https://www.anthropic.com/engineering/building-effective-agents
- Wikipedia, Knowledge graph: https://en.wikipedia.org/wiki/Knowledge_graph
- Wikipedia, Ontology (information science): https://en.wikipedia.org/wiki/Ontology_(information_science)
- Pydantic models (used from lecture 01): https://pydantic.dev/docs/validation/latest/concepts/models/

## 16. Answer key

### Predict first (section 8)
1. It could still run the whole pipeline on any pages you feed it (read, extract, verify, merge, graph, rank, explain) because those are ordinary functions. It could no longer choose what to search or fetch next, or decide when it had enough.
2. **Verify** (`pipeline/verify.py`). No AI: it is a substring check.
3. A paid model call in extraction (or later the agent's own decisions). Principle 6 (budgets), via `max_usd` in `config/MindMap.toml`, currently `0.0`.
4. Any pipeline stage, such as verify or merge, using a small hand-made fixture (a short page text and a few candidate claims).
5. Both definitions, side by side with who said them, and the concept marked contested. Picking one would hide a real disagreement from a newcomer.

### Exercise 1
There is no single right answer. Check: seven rows; every excerpt is findable with Ctrl/Cmd+F in your own file; each link uses one of the four types; any disagreement is shown, not resolved; each explanation uses only your recorded definition. If a concept had a definition you couldn't quote exactly, it should have been dropped. The step you hesitated at is the one the project spends most effort on (often steps 3, 4 and 5).

### Exercise 2
| # | Result | Reason | What the check would not catch |
|---|---|---|---|
| 1 | KEEP | Excerpt appears exactly in page A | nothing; claim and excerpt agree |
| 2 | DROP | Page A says "rear wheel", not "back wheel"; paraphrased excerpt | The idea is true, but the excerpt is not a quote |
| 3 | Depends on your decision | Page B has "A bicycle has two wheels" with a capital A. An exact-case check drops it; a case-insensitive check keeps it | This is the normalisation decision made in section 05 |
| 4 | KEEP | "was developed in the 19th century" is on page B | The statement says "invented" and the page says "developed"; a human would check wording drift |
| 5 | KEEP (passes the check) | Excerpt is on page C | It is an **opinion** from a tier 5 blog stated as fact. The check can't see that; tier and later review matter |
| 6 | KEEP (passes the check) | The excerpt is genuinely on page A | The excerpt is about **brakes** but the statement is about **gears**: the quote doesn't support the claim. Only a support check (section 09) catches this |

### Exercise 3
Scores (pages + links): wheel 11, frame 10, pedal 9, gear 8, brake 7, handlebar 7, chain 6, tyre 5, derailleur 4, saddle 3.
- **Core:** wheel, frame, pedal. **Inner:** gear, brake, handlebar, chain, tyre, derailleur, saddle. **Outer:** "A. Inventor", "Bicycle Repair for Beginners".
- (a) Brake lands **inner**. Many people would say a brake is essential and belongs in the core; the rule only counts mentions and links, so it misses "essential for safety". Either answer is acceptable if you explain it.
- (b) "Pages mentioning" is computed after merge (names combined, so "brake" and "the brake" count once). "Links" is a graph property (how many edges touch the node).
- (c) Examples: a very common word scores high just by being common; a concept with a crucial role but few mentions is pushed outward; page counts are inflated if one site is copied onto many pages.

### Exercise 4
1. **Five** tool calls, all chosen by the agent: search, fetch, read, extract, search (search is used twice). Step 6 is a budget stop, not a tool call.
2. Step 5: the agent noticed no people had been found (the outer ring was empty).
3. 0.002 + 0.0 + 0.0 + 0.010 + 0.002 + 0.0 = **$0.014**.
4. The **budget** decided (`who: budget`). The run was **cut off**, not finished by the agent's choice. The map will have no people (and nothing from the history search, since no second page could be fetched).
5. The raw LLM request and response for the extract call (and the saved clean text) should be on disk under the run folder (principle 1); the trace only references paths and counts. Without the saved model request and response you could not replay or audit step 4 exactly.

### Exercise 5
Check against section 1: topic → orchestrator → search, fetch, read, extract → verify, merge, graph, rank, explain → three outputs (graph.json, MindMap.html, trace.jsonl). The orchestrator decides; extract uses a model to read text; everything else is ordinary code.
