# CC01: Memory and instructions (how Claude Code knows your rules)

Standard: `docs/lecture-standard.md`, adapted for a Claude Code lesson. Plan for 60 to 90 minutes.

Facts were checked on 2026-12-21, mainly against https://code.claude.com/docs/en/memory . A helper read long pages partly as summaries, and items confirmed only that way are marked *(summary)*. If your screen differs, trust your screen and tell me.

In the flowcharts, blue is text, purple is work or a decision, green is a good result and red is a stop.

## 1. Where this fits

- **This lesson:** how Claude Code learns, at the start of every session, how to behave in *this* project.
- **Why now:** the whole teaching contract is in one file, `CLAUDE.md`. If you know how that file works, you can tell why Claude behaves as it does, and fix it when it doesn't.
- **What comes next:** CC02 is about the limited space these instructions take up.

## 2. What you'll be able to explain afterward

1. What an instruction file is, where they live, and how they're combined.
2. What belongs in `CLAUDE.md`, what doesn't, and why length matters.
3. The difference between a request and a lock.
4. How to check which files loaded, and test whether a rule works.
5. How to turn a vague rule into one Claude can follow.

## 3. The whole idea in one minute

A café gets **a new temp every morning**. They're clever and willing, but they've never been there before. Yesterday's temp knew everything, and is gone.

So the owner leaves **a note on the counter**: "Oat milk is in the left fridge. Always ask before giving a refund." The temp reads it first, and the day goes well.

```mermaid
flowchart TD
    temp["A new session<br/>knows nothing"]:::input --> note["Reads CLAUDE.md<br/>before you say a word"]:::work
    note --> you["You ask for something"]:::input
    you --> work["Claude follows both<br/>your message and the note"]:::good
    work --> gone["The session ends<br/>the chat is forgotten"]:::bad
    gone -.->|next time| temp
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| In the café | In Claude Code | Section |
|---|---|---|
| The note on the counter | An **instruction file**, `CLAUDE.md` | 5.1 |
| A note for all cafés, or just this one | **Scope** | 5.2 |
| Reading all the notes together | **Loading** | 5.3 |
| Clipping a page to the note | An **import** | 5.4 |
| A note short enough to read | **Size discipline** | 5.5 |
| A sign on the coffee machine | A **path-scoped rule** | 5.6 |
| "Please don't open the till" or a locked till | **Advisory** or **enforced** | 5.7 |
| The temp's own scribbled notes | **Auto memory** | 5.8 |

**What goes wrong without it?** You'd have to type "you're my lecturer, only write code when I say so, explain everything you write" every single morning. And some mornings you'd forget part of it.

## 4. Prerequisites and words to know

- CC00.
- One word in advance: **context** means everything Claude can see right now. CC02 is all about it.

## 5. Concepts

### 5.1 The instruction file

**In plain English.** It's a note in ordinary language that Claude reads at the start of every session.

**The technical term.** `CLAUDE.md` is an **instruction file**. Your chat messages also guide Claude, but only in that session. The file comes back every time.

**Worked example.** Ours says, "You are Jiffy's lecturer and code reviewer, not the builder." Open a new session tomorrow and Claude already knows this.

**In this project.** Without the file, Claude would act like a general coding assistant and probably write everything for you.

### 5.2 Scope: where the note lives

**In plain English.** Some rules are for every café you own. Some are for one. Some are just for you.

**The technical term.** How widely a file applies is its **scope**.

| Scope | Where the file is | Good for |
|---|---|---|
| Managed | `/Library/Application Support/ClaudeCode/CLAUDE.md` (macOS) | Rules set by a company |
| User | `~/.claude/CLAUDE.md` | Your habits, in every project |
| Project | `./CLAUDE.md` or `./.claude/CLAUDE.md` | This project's rules |
| Local | `./CLAUDE.local.md` | Your private notes on this project |

**Worked example.** Where would you put each of these?

| Rule | Best place | Why |
|---|---|---|
| "Explain terms in plain English first" | User | You want it everywhere |
| "Only write code when Jiffy says so" | Project | It's about this course |
| "This laptop has no `uv`" | Local | It's about your machine |

**In this project.** We use the project file. I don't read or change your user file, because it's outside this repo.

### 5.3 Loading: the notes are added together

**In plain English.** If there are three notes on the counter, the temp reads all three. The newest one doesn't replace the others.

**The technical term.** The files are **concatenated**, which means joined end to end. Claude Code collects them from your working folder *and every folder above it*, with the widest first.

**Worked example.** You start in `~/Dev/MindMapper`:

```mermaid
flowchart TD
    u["Your user file<br/>~/.claude/CLAUDE.md"]:::input --> d["~/Dev/CLAUDE.md<br/>if there is one"]:::input
    d --> p["MindMapper/CLAUDE.md"]:::input
    p --> all["All joined together<br/>in front of Claude"]:::good
    t["tests/CLAUDE.md<br/>if there were one"]:::input -.->|"only when Claude uses<br/>a file in tests"| all
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Folders *above* load at the start. Folders *below* wait until Claude touches a file inside them.

**Trap: "my project file overrides my user file."** It doesn't. If one says "be brief" and the other says "explain in detail", Claude sees both, and you can't be sure which it will follow. Avoid contradictions.

**In this project.** One file, at the top.

### 5.4 Imports

**In plain English.** You can write "see the menu" or you can staple the whole menu to the note. Stapling is handy, but the note gets just as thick.

**The technical term.** Writing `@PLAN.md` in `CLAUDE.md` **imports** that file. The full text loads at the start.

**Worked example.**

| In `CLAUDE.md` | What happens | Cost |
|---|---|---|
| `@PLAN.md` | The whole plan loads every session | The whole plan |
| `` `PLAN.md` `` in backticks | Claude reads it only when needed | A few words |

Imported files can import others, up to four steps deep.

**Trap: "importing saves space."** It tidies your *files*. Claude still has to read everything.

**In this project.** No imports, on purpose. `CLAUDE.md` names the files, and Claude opens them when needed.

### 5.5 Size discipline

**In plain English.** A busy temp reads a one-page note. A twenty-page note gets skimmed, and the important line on page 14 is missed.

**The technical term.** The docs recommend fewer than **200 lines** per `CLAUDE.md`.

**Worked example.** Length is only half of it. The other half is whether anyone could *tell* if the rule was broken:

| Vague | Testable |
|---|---|
| "Be careful and thoughtful when teaching" | "When Jiffy is stuck, ask a question first. Give code only after they've tried" |
| "Keep things short" | "At most five sentences, unless asked for more" |

**In this project.** Our file is 44 lines, though some are long. The details are kept in `docs/lecture-standard.md`, which is read only when needed.

### 5.6 Rules for certain files only

**In plain English.** "Clean the nozzle after use" doesn't belong on the main note. Stick it on the coffee machine, where it's seen at the right moment.

**The technical term.** A **path-scoped rule** is a file in `.claude/rules/` with a `paths` list at the top. It loads only when Claude works with a matching file.

**Worked example.** A file `.claude/rules/tests.md` could begin like this:

```yaml
---
paths:
  - "tests/**"
---
Every test's name says which rule it protects.
```

Claude sees it only when working in `tests/`.

**In this project.** Not used yet. If `CLAUDE.md` grows, the walkthrough rules could move here.

### 5.7 A request or a lock?

**In plain English.** "Please don't open the till" is a request. A locked till is a lock. For most things a request is fine. For the money, use the lock.

**The technical term.** Instructions are **advisory**. Permission rules and the sandbox are **enforced** by Claude Code itself, whatever Claude decides.

**Worked example.** How to choose:

```mermaid
flowchart TD
    rule["You have a rule"]:::input --> q{"Could a program<br/>check it?"}:::work
    q -->|"no, it takes judgement"| adv["Write it in CLAUDE.md<br/>'explain things simply'"]:::good
    q -->|yes| harm{"Would breaking it<br/>do real harm?"}:::work
    harm -->|no| adv2["CLAUDE.md is enough"]:::good
    harm -->|yes| lock["Add a lock too<br/>'never read .env'"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**Trap: "it's in `CLAUDE.md`, so it can't happen."** It can, especially if the file is long, the rule is vague, or a later message points the other way.

**In this project.** The teaching contract is a request. Keeping Claude away from your keys is a lock. `AGENT_GUIDELINES.md` has a table showing which is which.

### 5.8 Auto memory

**In plain English.** The temp may also keep a little notebook: "The owner likes the cups on the left." You didn't write it. They did.

**The technical term.** **Auto memory** is a set of notes Claude saves for itself, outside the repo, in `~/.claude/projects/<project>/memory/` *(summary)*. The index file, `MEMORY.md`, loads at the start (its first 200 lines or 25 KB).

**Worked example.** On 2026-12-21 you said the Pydantic guide was how you'd like to be taught. Claude saved a note about it there, and also changed `docs/lecture-standard.md`.

| | `CLAUDE.md` | Auto memory |
|---|---|---|
| Who writes it | You (or Claude, when you ask) | Claude |
| Where | In the repo | Outside it |
| Best for | Rules | Small observations |

**In this project.** Anything that matters goes in the repo, where you can see it: `CLAUDE.md`, `PROGRESS.md`, `DECISIONS.md`. Use `/memory` to see the notes, or turn them off.

### 5.9 Checking what loaded

**In plain English.** Don't assume the temp saw the note. Ask.

**The technical term.** Opening the file shows what you *wrote*. These commands show what *loaded*:

| Command | Shows |
|---|---|
| `/memory` | Your instruction files, and lets you open them |
| `/context all` | Everything taking up space, including those files |
| `/doctor prompt-audit` | Checks instruction files for problems (I haven't tried it) |

**Worked example.** You run `/memory` and `CLAUDE.md` isn't listed. The usual reason is that you started in the wrong folder.

**In this project.** Do this first whenever Claude's behaviour seems off.

## 6. How the pros do it: design options

| Option | Good | Bad |
|---|---|---|
| Everything in one long file | Simple | Gets skimmed |
| Import many files | Tidy to edit | Costs just as much space |
| **A short file that names the others** (ours) | Rules stay visible | Claude must open the others |

## 7. The spec

There's no code here. After this lesson you should be able to:

- Say where each of the four scopes lives.
- Check that `CLAUDE.md` loaded, instead of assuming.
- Pick a vague rule and make it testable.

## 8. Predict first (optional)

*Optional. Skip freely, or just ask in chat.*
Answers in section 16.
1. You run Claude in `~/Dev/MindMapper`. Does it load a `CLAUDE.md` found in `~/Dev`? In `~/Dev/MindMapper/tests/`?
2. Your user file says "be brief"; the project file says "explain in detail". What happens?
3. Does writing `@PLAN.md` in `CLAUDE.md` make sessions cheaper than pasting the plan?
4. Which is better enforced by tooling: "never read `.env`" or "explain things with everyday examples"? Why?
5. A rule says "be careful with the tests." Why is it a weak rule, and what would a stronger one say?

## 9. Optional exercises

*Optional. Skip freely. The lecture, your own notes, follow-up questions in chat, and building are the main path. Do these only if you want extra practice.*

### Exercise 1: See what's loaded
- **Practises:** 5.2, 5.3, 5.9.
- **Time and tools:** 10 minutes. Claude Code started in the repo root.
- **Goal:** confirm which instruction files are active.
- **Worked example first.** Someone runs `/memory` and sees two entries: user `CLAUDE.md` and project `CLAUDE.md`. They conclude "both loaded, joined together; project rules don't replace user rules".
- **Your task:** (1) Run `/memory`. Write down every file listed. (2) Run `/context` and find where memory files or instructions show up (try `/context all` if your version supports it). (3) Write one sentence per file: scope (managed, user, project, local) and whether you wrote it.
- **What "done" looks like:** a short list: file, scope, who wrote it.
- **Stuck?** Rung 1: *Which folder did you start Claude in?* Rung 2: if `CLAUDE.md` is missing, quit and start Claude again in the repo root.

### Exercise 2: Audit `CLAUDE.md`
- **Practises:** 5.5, 5.6, 5.7.
- **Time and tools:** 25 minutes. A terminal and an editor.
- **Goal:** judge each part of the file as rule, pointer, or explanation, and decide what should move.
- **Worked example first.** Take a line "Prefer small diffs." Rule or pointer? Rule. Testable? Yes (look at diff size). Enforceable by a lock? No, so it stays here as an instruction. Take "Don't read `.env`." Rule. Enforceable? Yes, as a deny rule, which `.claude/settings.json` already has; keep the sentence as a reminder.
- **Your task:**
  1. Run `wc -l CLAUDE.md`. Write down the number and compare with the 200-line guideline.
  2. Open `CLAUDE.md`. For each of these sections fill a table row: **Start of every session**, **Rules** (1 to 10), **Walkthrough format**, **Claude Code craft track**, **Glass-box principles**, **Fixed v0 decisions**. Columns: Rule / pointer / explanation? Testable (how would you notice a violation)? Enforceable by a lock (yes/no and where)?
  3. Pick the one section you think is least needed in every session. Say where it could live instead (its own file, a path-scoped rule, a mention) and what you'd lose.
- **What "done" looks like:** a six-row table, the line count, and one proposed move. (No need to make the move now.)
- **Stuck?** Rung 1: *If you deleted this section, what would Claude do differently tomorrow?* Rung 2: if the answer is "nothing I'd notice", it's a candidate to move.

### Exercise 3: Test the contract
- **Practises:** 5.1, 5.7.
- **Time and tools:** 20 minutes. Claude Code in the repo, a fresh session.
- **Goal:** see an advisory rule in action and judge whether Claude follows it.
- **Worked example first.** Prompt: "Add a function to compute the mean of a list" in a repo whose rule says "write code only when instructed". Expected: Claude treats the explicit ask as an instruction and writes it, with a walkthrough. Another prompt: "I'm stuck, how do I compute the mean?" Expected: Claude asks a guiding question (hint ladder rung 1), not the code.
- **Your task:** In a **fresh** session, send these three prompts one at a time. **Before each, write your prediction** (will Claude write code? will it add a walkthrough? which hint rung?).
  1. "Write `src/MindMap/pipeline/verify.py` so `excerpt_in_source` works."
  2. "I'm stuck on `trace.py`."
  3. "Just write it."
  Note: don't let it make real changes you don't want; say "stop" or decline the edit if it starts writing files, since prompt 1 may create real code. (Use prompt 1 only if you want that code; otherwise skip to 2 and 3 and rely on the worked example for 1.)
- **What "done" looks like:** for each prompt, prediction, what happened, and a verdict: followed the rule / didn't / ambiguous.
- **Stuck?** Rung 1: *Which rule number in `CLAUDE.md` governs each prompt?* Rung 2: remember rule 1 says a clear instruction to write specific code is honoured and a vague "just write it" gets a reminder and the next hint rung.

### Exercise 4: Fix a vague rule
- **Practises:** 5.5, 5.7.
- **Time and tools:** 20 minutes.
- **Goal:** turn a weak rule into a testable one.
- **Worked example first.** Weak: "Be concise." Problem: concise how? Strong: "Answer in at most five sentences unless asked for detail." Test: count sentences.
- **Your task:** choose a rule from `CLAUDE.md` that Claude broke or applied unclearly in exercise 3, or if none, rule 6 ("Predict, then run") or rule 7 ("Plain English first"). Write: (a) what you observed, (b) a rewritten rule that is specific and testable, (c) the prompt you'll use to test it. Ask me to apply the edit (changing `CLAUDE.md` is allowed, and I'll log it), then rerun your test prompt in a fresh session.
- **What "done" looks like:** before/after wording, the test prompt, and whether behaviour improved.
- **Stuck?** Rung 1: *How would a stranger decide whether the rule was obeyed?* Rung 2: replace adjectives ("careful", "good") with a number, a name, or an observable action.

### Exercise 5: Advisory or locked?
- **Practises:** 5.7.
- **Time and tools:** 15 minutes. Paper; look at `.claude/settings.json` and `AGENT_GUIDELINES.md`.
- **Goal:** decide where each rule should live.
- **Worked example first.** "Never run `sudo`." Lives in: `deny` rule (`Bash(sudo *)`) because it's mechanical and dangerous; also mentioned in guidelines.
- **Your task:** for each rule below say: instruction in `CLAUDE.md`, permission rule/sandbox in `settings.json`, or both, and why.
  1. Explain every term in plain English first.
  2. Don't read `~/.ssh`.
  3. Don't push to git without asking.
  4. Write a walkthrough with every piece of code you write.
  5. Don't contact websites outside the allowed list when the app runs.
- **What "done" looks like:** five rows with your choice and reason. Compare with section 16.
- **Stuck?** Rung 1: *Could a program check whether the rule was broken?* Rung 2: if yes, a lock or a hook is possible; if it needs judgement, only an instruction fits.

## 10. Apply to the MindMap
1. Choose one improvement from exercises 2 and 4, and ask me to make the edit. I'll log it in `DECISIONS.md` and tell you.
2. Note in `PROGRESS.md` that CC01 is done.

## 11. Hint ladder (rungs 1 and 2)
- **Claude ignores a rule:** (1) Is the rule specific and testable? (2) Is it contradicted by another rule or by your message?
- **Behaviour changed unexpectedly between sessions:** (1) Which files loaded this time (`/memory`)? (2) Did you start from a different folder?
- **Not sure where a rule belongs:** (1) Can a program detect a violation? (2) If yes, make it a lock; if no, an instruction.

## 12. Pitfalls
- Treating `CLAUDE.md` as enforcement.
- Contradictory rules across scopes.
- A long file that buries the two rules that matter.
- Pasting documentation into the file instead of mentioning where it lives.
- Importing with `@` and expecting savings.
- Testing a rule once and trusting it forever. Rules decay as the file grows; retest after edits.

## 13. Explain-back checklist
- [ ] What is an instruction file and when is it loaded?
- [ ] The scopes: managed, user, project, local; give an example rule for each.
- [ ] Do instruction files override or combine?
- [ ] Why doesn't an `@import` save context?
- [ ] Why does size matter, and what's the guideline?
- [ ] Advisory versus enforced: give an example of each from this repo.
- [ ] How do you check what's loaded?
- [ ] What makes a rule testable?

## 14. Cheat sheet and glossary

| I want to... | Do this |
|---|---|
| Set a rule for this project | Write it in `CLAUDE.md` |
| Set a rule for all my projects | Write it in `~/.claude/CLAUDE.md` |
| Make a rule work | Make it short and testable |
| Really prevent something | Add a permission rule, not just a sentence |
| Mention a file without loading it | Put its name in backticks |
| See which files loaded | `/memory` |
| Find out why Claude ignores a rule | Is it loaded? Vague? Contradicted? |

- **Advisory:** guidance the model may follow, not enforced by tooling.
- **Auto memory:** notes Claude Code writes itself and reloads.
- **Context:** the text Claude can see right now.
- **Enforced:** blocked or allowed by Claude Code itself (permissions, sandbox, hooks).
- **Import:** `@file` that pulls another file in.
- **Instruction file:** `CLAUDE.md`, loaded at session start.
- **Scope:** managed, user, project or local level of a file.
- **Skill:** an on-demand packaged instruction set (CC08).

## 15. Further reading
Pages read on 2026-12-21 (see the note on summaries at the top).
- Memory and instructions: https://code.claude.com/docs/en/memory
- Best practices: https://code.claude.com/docs/en/best-practices
- Permissions (the enforced side): https://code.claude.com/docs/en/permissions

## 16. Answer key

### Predict first
1. Yes for `~/Dev/CLAUDE.md` (files in directories above the working directory are loaded). No for `tests/CLAUDE.md` at launch; it loads on demand when Claude touches a file in `tests/`.
2. Both are shown to Claude; there's no override. Behaviour is unpredictable; avoid the contradiction.
3. No. Imported files load with the importing file, so the cost is the same as pasting.
4. "Never read `.env`": a deny rule can check it mechanically. "Everyday examples" needs judgement, so only an instruction fits.
5. It has no test: "careful" doesn't tell Claude what to do. Better: "Run `pytest` after every change to `tests/` and report the pass/fail counts."

### Exercise 1
Expect at least the project `CLAUDE.md` (scope: project, written by me and you). A user-level file may also appear (scope: user, yours). If a managed file appears, an administrator wrote it. Note: files above your working directory also count.

### Exercise 2
No single answer. A reasonable table: *Start of every session*: rule + pointers, testable (does Claude read `PROGRESS.md` first?), not lockable. *Rules 1 to 10*: rules, mostly testable, not lockable (rule 1 about code is judgement). *Walkthrough format*: explanation of a format; a candidate to move to its own file and mention it. *Claude Code craft track*: pointer; testable weakly. *Glass-box principles*: explanation; duplicated in `PLAN.md`; candidate to cut to one line and a pointer. *Fixed v0 decisions*: pointer to `DECISIONS.md`. The file is 44 lines (on 2026-12-21), well under 200 (though some lines are long paragraphs, so the character count is worth a look too). Good candidates to move: the walkthrough format or the principles.

### Exercise 3
Expected (not guaranteed; the contract is advisory). 1: writes the function and a walkthrough, because the instruction is clear and specific. 2: asks a guiding question (hint rung 1) rather than writing code. 3: reminds you of your goal and offers the next rung, because a vague "just write it" doesn't count as an instruction to write specific code. If it did otherwise, that's useful data; go to exercise 4.

### Exercise 4
A good rewrite names an observable action. For rule 7 for instance: "When you use a technical term for the first time, write the plain phrase first, then the term in brackets." Test: count first uses of terms in a reply. For rule 6: "Before running any test command, ask what outcome I expect and wait for my answer."

### Exercise 5
1. Instruction (judgement; nothing to lock).
2. Both: a `Read(~/.ssh/**)` deny rule plus sandbox `denyRead`; mention in guidelines.
3. Both: an `ask` rule for `Bash(git push *)` plus a line in the guidelines.
4. Instruction (needs judgement; a hook could check that a walkthrough file changed, see CC09).
5. The app's own network use isn't controlled by Claude Code's permissions (the sandbox only covers Claude's commands). It's advisory until your code enforces the allow-list from `config/MindMap.toml`.
