# CC02: Context is your budget (how a session fills up, and what to do about it)

Standard: `docs/lecture-standard.md`, adapted for a Claude Code lesson. Plan for 60 to 90 minutes.

Facts were checked on 2026-12-21, mainly against https://code.claude.com/docs/en/costs and https://code.claude.com/docs/en/best-practices . A helper read long pages partly as summaries, and items confirmed only that way are marked *(summary)*. If your screen differs, trust your screen and tell me.

In the flowcharts, blue is text, purple is work or a decision, green is a good result and red is a problem.

## 1. Where this fits

- **This lesson:** what Claude can see, why long sessions get worse, and how to keep them healthy.
- **Why now:** you're spending hours in sessions. Knowing when to start fresh saves time and money.
- **Builds on CC01:** instruction files take up some of this same space.

## 2. What you'll be able to explain afterward

1. What the context window is, and what fills it.
2. Why long sessions get slower, costlier and less reliable.
3. What `/clear`, `/compact`, `/rewind`, `/resume` and `/context` do, and when to use each.
4. Why important facts go in files, not in chat.
5. How to write a note that lets a fresh session catch up in a minute.

## 3. The whole idea in one minute

Your assistant works at **a desk of fixed size**. Everything they should think about has to be on it: the rules, the conversation, every document they've opened.

There's a catch. Each time you ask something, they **read everything on the desk again, from the top**.

```mermaid
flowchart TD
    rules["The rules<br/>CLAUDE.md"]:::input --> desk["<b>The desk</b><br/>the context window"]:::work
    chat["Everything you both said"]:::input --> desk
    files["Every file Claude opened"]:::input --> desk
    out["Every command's output"]:::input --> desk
    desk --> read["All of it is read again<br/>for every message"]:::work
    read --> full{"Is the desk<br/>nearly full?"}:::work
    full -->|no| ok["Clear, focused answers"]:::good
    full -->|yes| bad["Slower, costlier,<br/>easier to miss things"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| At the desk | In Claude Code | Section |
|---|---|---|
| The desk | The **context window** | 5.1 |
| How we measure paper | **Tokens** | 5.2 |
| What's piled on it | Files, output, chat, rules | 5.3 |
| Looking at the pile | `/context` | 5.4 |
| Clearing the desk | `/clear` | 5.5 |
| Swapping a pile for one page of notes | `/compact` | 5.6 |
| "Go back to before that" | `/rewind` | 5.7 |
| Coming back to yesterday's desk | `/resume` | 5.8 |
| The filing cabinet | Your project's files | 5.9 |

You can't buy a bigger desk. But you can decide what goes on it, and when to clear it.

## 4. Prerequisites and words to know

- CC01.
- Every new word is explained when it first appears.

## 5. Concepts

### 5.1 The context window

**In plain English.** If it's on the desk, Claude can use it. If it isn't, Claude doesn't know it.

**The technical term.** The **context window** is the most text a model can take in at once. It isn't a memory of everything that ever happened. It's what is visible *now*.

**Worked example.** At 10:00 you say, "The field is called `trust_tier`." At 11:30 Claude writes `trust_level`. What could have happened?

- The desk filled up, and that detail was summarised away.
- It's still there, but buried under a hundred other things.
- You started a new session, so it was never on this desk.

The cure is the same each time: put the decision in a file.

**In this project.** Reading lectures, running tests and reviewing code all share this one space.

### 5.2 Tokens

**In plain English.** Models don't read letter by letter or word by word. They read small chunks. A short, common word is often one chunk. A long, rare one may be several.

**The technical term.** Each chunk is a **token**. Both the size of the desk and the price are counted in tokens.

**Worked example.** "cat" is probably one token. "Antidisestablishmentarianism" is certainly longer, and likely several. I'm not giving a fixed words-to-tokens number, because it depends on the model and the text.

**In this project.** This is why `CLAUDE.md` is short, and why you shouldn't paste in a whole log.

### 5.3 What fills the desk

**In plain English.** Usually not your messages. It's mostly the documents Claude opened, which you may not even notice.

**The technical term.** What a tool gives back is called a **tool result**. It stays in the conversation, and the whole conversation is sent again with every message.

**Worked example.** You ask, "What's the title of lecture 01?"

| Step | What lands on the desk |
|---|---|
| Your question | A few words |
| Claude opens the file | The *whole* lecture, thousands of words |
| Claude's answer | A few words |
| Your next ten questions | The whole lecture goes along each time |

The usual suspects, roughly from most to least surprising:

1. Files and command output.
2. The conversation itself.
3. Instruction files.
4. Descriptions of the tools Claude may use.

**In this project.** Read lectures in your editor. That uses no tokens at all. Save Claude for questions and reviews.

### 5.4 Looking at the desk: `/context`

**In plain English.** Don't guess how full it is. Look.

**The technical term.** `/context` shows what's using the space. `/usage` shows how much you've used overall.

**Worked example.** Run `/context`. Ask Claude to read a long file. Run `/context` again. The difference is what that file cost you.

**In this project.** Check it before deciding whether to clear or compact.

### 5.5 `/clear`: start with an empty desk

**In plain English.** Sweep everything off. Only the rules come back.

**The technical term.** `/clear` starts a new, empty conversation. The old one isn't deleted. You can reopen it with `/resume`. Give it a name to find it more easily: `/clear schema-work`.

**Worked example.** You've finished the schema and want to do lesson CC03. Nothing from the schema work will help. `/clear`.

**Trap.** Anything said only in chat isn't on the new desk. Update `PROGRESS.md` *first*.

**In this project.** Clear between unrelated tasks. The docs advise this too.

### 5.6 `/compact`: swap the pile for a page of notes

**In plain English.** You're in the middle of something, so you can't sweep it all away. Instead, the pile is replaced by one page of notes. You keep the thread, but lose the fine print.

**The technical term.** This is **compaction**. Claude Code also does it by itself when the space is nearly full.

**Worked example.** You've been chasing a bug for an hour. You can say what the notes must include:

`/compact keep: the failing test's name, the two fixes that didn't work, the likely cause`

Plain `/compact` might keep only "worked on a failing test".

**Trap: "compacting is free."** To write the notes, Claude has to read the whole pile once more. The docs point out that this is itself a large request.

**In this project.** Use it *during* a task. Between tasks, use `/clear`.

### 5.7 `/rewind`: go back

**In plain English.** "Pretend that last part never happened."

**The technical term.** `/rewind` (or Esc twice in an empty box) returns you to an earlier point in the conversation, the code, or both.

**Worked example.** Claude misunderstands and edits the wrong file. You could argue for ten messages, but all ten would then stay on the desk and confuse things. Rewind, and ask again more clearly.

**In this project.** Cheap insurance when trying an idea. CC00, section 5.6, mentions one limit.

### 5.8 `/resume`: return to an old desk

**In plain English.** You can come back to yesterday's desk exactly as you left it, mess included.

**The technical term.** `/resume` reopens an earlier session. `/rename` gives the current one a name.

**Worked example.** You're back after a weekend:

| | Reopen the old session | Start fresh and read `PROGRESS.md` |
|---|---|---|
| What Claude knows | Everything, including wrong turns | What the notes say |
| How full is the desk? | As full as you left it | Nearly empty |
| Best when | You stopped mid-thought | The old session was long |

**In this project.** Starting fresh is our normal way.

### 5.9 Files are the filing cabinet

**In plain English.** The desk gets cleared. The cabinet doesn't. If something must last, file it.

**The technical term.** Keeping facts outside the conversation is called **externalised state**.

| File | What it remembers |
|---|---|
| `PROGRESS.md` | Where you are, and what's next |
| `DECISIONS.md` | What was decided, and why |
| Lectures and walkthroughs | What was taught and built |

**Worked example.** Two notes about the same afternoon:

| Weak | Useful |
|---|---|
| "Working on the schema." | "Schema: 33 of 37 tests pass. Next: refuse unknown fields. Open question: can a person list the same source twice?" |

With the second, a complete stranger could carry on.

**In this project.** That's why every session starts by reading `PROGRESS.md` and ends by updating it.

### 5.10 Good habits

**In plain English.** Here's how to choose, most of the time:

```mermaid
flowchart TD
    q1{"Did Claude just<br/>go the wrong way?"}:::work -->|yes| q2{"Corrected it<br/>twice already?"}:::work
    q1 -->|no| q3{"Is this still<br/>the same task?"}:::work
    q2 -->|no| rw["/rewind<br/>and ask more clearly"]:::good
    q2 -->|yes| cl["Save notes, /clear,<br/>write a better first message"]:::good
    q3 -->|no| cl2["Save notes, then /clear"]:::good
    q3 -->|"yes, but it's getting full"| co["/compact keep: ..."]:::good
    q3 -->|"yes, and there's room"| go["Carry on"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**The technical term.** People call this **session hygiene**.

**Worked example.** Why clear after two failed corrections *(summary)*? Because the desk is now covered in wrong answers, and Claude keeps reading them. A fresh start with a good first message works better:

> `test_link_cannot_point_at_itself` fails with this error: (5 lines). The code is the `Link` class in `schema.py`. I've already tried X and Y.

Two more habits:

- **Paste the five lines that matter,** not the whole log.
- **Send big searches to a helper.** A **subagent** has its own desk, and brings back only a summary (CC10).

**In this project.** One task per session, with notes in files.

## 6. How the pros do it: design options

| Option | Good | Bad |
|---|---|---|
| One endless session | Convenient | Gets worse and costs more |
| Compact again and again | Keeps the thread | Loses detail each time |
| **Short sessions, with notes in files** (ours) | Predictable and cheap | You have to write the notes |

## 7. The spec

There's no code here. After this lesson you should be able to:

- See how much space a file took.
- Recover from a `/clear` using only the files.
- Choose the right command for a situation.

## 8. Predict first (optional)

*Optional. Skip freely, or just ask in chat.*
Answers in section 16.
1. You read a 300-line file with Claude and then ask ten unrelated questions. Is the file still costing you? Why?
2. What survives a `/clear`?
3. `/compact` and `/clear`: which keeps some memory of the conversation?
4. After two failed fixes in a row, what does the advice say to do next?
5. Why might a fresh session plus `PROGRESS.md` beat resuming a day-old long session?

## 9. Optional exercises

*Optional. Skip freely. The lecture, your own notes, follow-up questions in chat, and building are the main path. Do these only if you want extra practice.*

### Exercise 1: Measure what a file costs
- **Practises:** 5.3, 5.4.
- **Time and tools:** 15 minutes. Claude Code in the repo, a fresh session.
- **Goal:** see context grow with your own eyes.
- **Worked example first.** Someone runs `/context` at session start and sees about 5% used (mostly instruction files). They ask Claude to read a long file and run `/context` again: usage rises noticeably. They conclude "that read cost about X percent of my window".
- **Your task:** (1) In a fresh session run `/context`; note the biggest items and the total. (2) Ask Claude: "Read [lecture 01](../01-ontology-schema/0-overview.md) and tell me only its title." (3) Run `/context` again; note the change. (4) Say in one sentence why one word of answer cost so much.
- **What "done" looks like:** two readings of `/context`, the difference, and your one-sentence explanation.
- **Stuck?** Rung 1: *Where did the file's contents go after Claude read them?* Rung 2: remember tool results stay in the window.

### Exercise 2: Recover from files alone
- **Practises:** 5.5, 5.9.
- **Time and tools:** 20 minutes.
- **Goal:** prove `PROGRESS.md` is enough to restart.
- **Worked example first.** Someone finishes a task, edits their notes ("done: X; next: Y; open question: Z"), clears, says "start session", and the new session answers "you finished X; Y is next; Z is still open". The notes worked.
- **Your task:** (1) Do any small real task today (for example, read lecture 00's sections 1 to 5). (2) Ask Claude to wrap up and update `PROGRESS.md`. (3) Read the update yourself. Would a stranger know exactly where you stopped? Improve it if not. (4) `/clear`. (5) In the new session say "start session" and write down what Claude says it knows. (6) List anything it got wrong or missed, and fix the note.
- **What "done" looks like:** a before and after of the note, and Claude's recovered summary matching reality.
- **Stuck?** Rung 1: *What would you need to know if you'd been away a month?* Rung 2: write the next action, not just the current state.

### Exercise 3: Compact with a focus
- **Practises:** 5.6.
- **Time and tools:** 25 minutes.
- **Goal:** see what a plain and a focused compaction keep.
- **Worked example first.** After a debugging session, `/compact` alone summarises "worked on tests". `/compact keep: failing test, two failed fixes, suspected cause` keeps those three things. The second is more useful when you resume the same bug.
- **Your task:** (1) In a session where you have discussed at least three distinct things (for example lecture 01 concepts 5.1 to 5.3), write down three facts you'd want kept. (2) Run `/compact` plain. Ask Claude "what do you remember about X?" for each fact; record. (3) Rewind or repeat in a similar session with `/compact keep: <your three facts>`. Ask again; record. (4) Compare.
- **What "done" looks like:** a small table: fact, kept after plain compact?, kept after focused compact?
- **Stuck?** Rung 1: *Did you name the facts specifically?* Rung 2: if you can't rewind, simply repeat the experiment in a new session.

### Exercise 4: Choose the right tool
- **Practises:** 5.5 to 5.8, 5.10.
- **Time and tools:** 15 minutes. Paper.
- **Goal:** pick between continue, `/compact`, `/clear`, `/rewind`, and new session plus notes.
- **Worked example first.** Scenario: "Claude edited the wrong file two messages ago." Answer: `/rewind` to before the edit, because it restores code and conversation without the clutter.
- **Your task:** pick one option for each scenario and give a one-sentence reason.
  1. You finished lecture 01's schema and now want to start CC03.
  2. You're 40 messages into debugging one failing test and mid-way through the fix.
  3. Claude has failed to fix the same bug twice with your corrections.
  4. You just realised a request was ambiguous and Claude has started editing files in a direction you don't want.
  5. You're back after a long weekend and the previous session was long and wandering.
  6. You need to read twenty web pages for research without crowding your main session.
- **What "done" looks like:** six answers with reasons; compare with section 16.
- **Stuck?** Rung 1: *Is the task the same one or a new one?* Rung 2: *Would the old messages help or hurt the next step?*

### Exercise 5: Write a hand-off note
- **Practises:** 5.9.
- **Time and tools:** 15 minutes.
- **Goal:** write a note a stranger can act on.
- **Worked example first.** See 5.9: state, next action, open question.
- **Your task:** at the end of your next real work session, write a note under "Session log" in `PROGRESS.md` with exactly these four labelled lines: **Done**, **State** (numbers where possible, for example "33 of 37 tests pass"), **Next action**, **Open question**. Then test it by following only that note the next day.
- **What "done" looks like:** the note exists, and the next session could continue without asking you anything.
- **Stuck?** Rung 1: *Could you start work using only this note?* Rung 2: replace "working on X" with a number or a file name.

## 10. Apply to the MindMap
1. Use this routine for section 02: update `PROGRESS.md` when a group of tests turns green, `/clear` if the session has grown, and begin each session with "start session".

## 11. Hint ladder (rungs 1 and 2)
- **The session feels slow or confused:** (1) What does `/context` show? (2) Is the task finished, so a clear is cheaper than repair?
- **A fresh session doesn't know where you are:** (1) What does `PROGRESS.md` say about the next action? (2) Is the state precise (numbers, file names)?
- **Compact lost something important:** (1) Did you give a focus? (2) Is that fact in a file?

## 12. Pitfalls
- Keeping decisions only in chat.
- Never clearing; "just one more thing" for hours.
- Third and fourth correction attempts instead of a clear and a better first message.
- Reading large files through Claude when you only needed to read them yourself.
- Pasting entire logs.
- Assuming compaction preserves detail.
- Clearing before updating `PROGRESS.md`.

## 13. Explain-back checklist
- [ ] What is the context window, and what fills it?
- [ ] Why does a long session cost more per message?
- [ ] `/clear` vs `/compact` vs `/rewind`: what does each do and when would you use it?
- [ ] What survives a `/clear`?
- [ ] Why do decisions go in files?
- [ ] What goes in a good hand-off note?
- [ ] What does the advice say to do after two failed corrections?
- [ ] How would you notice a session has grown too big?

## 14. Cheat sheet and glossary

| Situation | Do this |
|---|---|
| New, unrelated task | Update `PROGRESS.md`, then `/clear` |
| Same task, getting full | `/compact keep: ...` |
| Claude went the wrong way | Esc, `/rewind`, ask more clearly |
| Two corrections didn't work | `/clear`, and write a better first message |
| Back after a break | Fresh session, "start session" |
| Not sure how full it is | `/context` |
| Something must be remembered | Put it in a file |

- **Auto-compaction:** automatic summarising when the window nears its limit.
- **Compaction:** replacing history with a summary.
- **Context window:** the text visible to Claude for one request.
- **Externalised state:** facts kept in files instead of in chat.
- **Request:** one call to the model; each carries the whole window.
- **Rewind:** roll back conversation and/or code to an earlier point.
- **Session:** one continuous conversation with Claude Code.
- **Token:** the chunk of text used to measure size and cost.

## 15. Further reading
Pages read on 2026-12-21 (see the note on summaries at the top).
- Managing costs and context: https://code.claude.com/docs/en/costs
- Best practices: https://code.claude.com/docs/en/best-practices
- Memory and instruction files: https://code.claude.com/docs/en/memory

## 16. Answer key

### Predict first
1. Yes. The file's contents are a tool result in the window and are resent with every request, whether or not you still need them.
2. Only files that load again: instruction files, and anything Claude re-reads from disk. The chat is gone.
3. `/compact` keeps a summary; `/clear` keeps nothing.
4. `/clear`, and write a better first message with what you've learned.
5. The fresh session starts uncrowded with exact, current state from files; the old session carries stale detail and may be near its limit.

### Exercise 1
`/context` rises after the read, by roughly the size of the file in tokens plus Claude's reply. One word of answer costs a lot because Claude had to read the whole file first, and the file stays in the window afterwards. A better approach for a question about a title: look yourself.

### Exercise 2
A good result: Claude's recovered summary names the last completed item, the next action and any open question. Typical misses: not knowing which stage of a build you're on (add numbers), forgetting an unrecorded decision (add to `DECISIONS.md`).

### Exercise 3
Expected: the plain compact tends to keep the broad topic and may drop specifics; the focused compact keeps the named facts. Results vary, so record what you saw rather than what you expected.

### Exercise 4
1. `/clear` (new unrelated task; update `PROGRESS.md` first).
2. Continue, possibly `/compact` with a focus naming the failing test and what's been tried; same task, history still useful.
3. `/clear` and rewrite a better first message; wrong attempts in the history steer Claude toward them.
4. Esc to stop, then `/rewind` to before the edits, then re-ask clearly.
5. New session plus "start session" and `PROGRESS.md`; the old window is long and stale.
6. Hand the reading to a subagent (CC10) so the pages don't fill your main window; until then, read them yourself and bring back notes.

### Exercise 5
A good note: **Done:** lecture 01 sections 1 to 5. **State:** stage B of the schema build, 20 of 37 tests pass. **Next action:** add constraints (stage C). **Open question:** should tier be an `Enum` or `int`? (answered in the spec: `int` 1 to 7).
