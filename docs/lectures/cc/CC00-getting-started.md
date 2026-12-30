# CC00: Getting started with Claude Code (from zero)

Standard: `docs/lecture-standard.md`, adapted for a Claude Code lesson. Plan for 60 to 90 minutes.

Facts were checked on 2026-12-21 against the official docs listed in section 15. A helper read long pages partly as summaries, and items confirmed only that way are marked *(summary)*. Buttons and menus change often. If your screen differs, trust your screen and tell me.

In the flowcharts, blue is a request, purple is work or a decision, green is a good result and red is a stop.

## 1. Where this fits

- **This lesson:** how to start Claude Code, ask for things, approve or refuse, stop it, and use the everyday commands.
- **Why first:** other lessons say "ask Claude to review your code" or "run `/clear`". This one makes those instructions mean something.
- **What comes next:** CC01 covers instruction files, and CC02 covers context.

## 2. What you'll be able to explain and do afterward

1. What Claude Code is, and the different ways to run it.
2. Start a session in this project that follows the course rules.
3. Read a permission prompt, decide, and know what each choice does.
4. Stop Claude, undo its changes, and choose a permission mode.
5. Use about ten commands and shortcuts.
6. Run the project's session routine: start, work, wrap up.

## 3. The whole idea in one minute

A normal chatbot is like **phoning an expert**. They tell you how to fix the tap, and you do the work.

Claude Code is like having **a handyman in your house**. You say what you want in ordinary words. They look around, pick up a tool, and do it. Before anything important, they ask: "Shall I?"

```mermaid
flowchart TD
    you["You say what you want"]:::input --> look["Claude looks around<br/>and picks a tool"]:::work
    look --> perm{"Allowed?"}:::work
    perm -->|yes| act["The tool runs"]:::work
    perm -->|no| no["Claude is told no"]:::bad
    act --> more{"Finished?"}:::work
    no --> more
    more -->|not yet| look
    more -->|yes| ans["Claude tells you<br/>what happened"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| With the handyman | In Claude Code | Section |
|---|---|---|
| The handyman | Claude Code | 5.1 |
| Front door or back door | Desktop app or terminal | 5.2 |
| One visit, to one house | A **session** in a **working directory** | 5.3 |
| "Please fix the tap" | A **prompt** | 5.4 |
| "Shall I drill here?" | A **permission prompt** | 5.5 |
| "Stop! Put it back" | **Esc** and `/rewind` | 5.6 |
| "Only look today, don't touch" | A **permission mode** | 5.7 |
| Instructions about the visit itself | **Slash commands** | 5.8 |
| Pointing: "that one there" | `@` and `!` | 5.9 |

**What goes wrong without this lesson?** People do one of two things. They say yes to everything without reading, or they're afraid to say yes to anything. Knowing what's happening lets you be both quick and safe.

## 4. Prerequisites and words to know

- Claude Code, which you already have.
- This project's folder: `~/Dev/MindMapper`.

## 5. Concepts

### 5.1 What Claude Code is

**In plain English.** It's an assistant with hands. It can open your files, change them and run commands, in a folder you choose.

**The technical term.** Claude Code is an **agentic coding tool**. That means a language model in a loop, with **tools** it can ask for (lecture 00, 5.7 and 5.8). A chat assistant only produces text.

**Worked example.**

| You type | The tool it uses | You get |
|---|---|---|
| "What's in `trace.py`?" | Read a file | An explanation |
| "Run the tests." | Run a command | The results |

You didn't copy or paste anything.

**In this project.** Here, Claude is your lecturer and reviewer, not your builder. It *could* write all your code. The rules in `CLAUDE.md` ask it not to.

### 5.2 Where you run it

**In plain English.** The same handyman can come in through different doors.

**The technical term.** The places you can run it are called **surfaces**.

| Surface | What it's like |
|---|---|
| Desktop app, **Code** tab | Buttons, panels and a list of sessions |
| Terminal | You type `claude` in a text window |
| VS Code or JetBrains | Inside your code editor |
| Web (claude.ai/code) | In your browser |

**Worked example.** In the desktop app: click Code, choose the folder, type in the box. In a terminal: run `cd ~/Dev/MindMapper`, then `claude`, then type.

**In this project.** You're using the desktop app. Everything here works in both, though a few commands behave differently. I'll point those out.

### 5.3 Session and working directory

**In plain English.** A session is one visit to one house. When the visit ends, the handyman forgets the conversation. But the shelves they put up are still there.

**The technical term.** A **session** is one continuous conversation. Its **working directory** is the folder it works in.

**Worked example.**

| After a session ends | Is it still there? |
|---|---|
| Files that were changed | Yes |
| What you said in chat | Only if you reopen that session |
| The rules in `CLAUDE.md` | Yes, loaded again next time |

**Trap: "it remembers yesterday."** A new session knows only what the files say, plus any notes it has saved (CC01).

**In this project.** Always start in `~/Dev/MindMapper` itself. If you start in the folder above, the project's rules and settings aren't loaded.

### 5.4 Prompts: how to ask

**In plain English.** "Fix the kitchen" could mean anything. "The left tap drips. Tell me why, but don't touch it yet" can't be misunderstood.

**The technical term.** A **prompt** is the message you send. A search works with a few keywords. A prompt works better as full sentences.

**Worked example.** A good prompt answers three questions:

| Question | Vague: "Fix the tests" | Clear |
|---|---|---|
| Which thing? | ? | "`tests/test_llm.py` fails." |
| What do you want? | ? | "Explain why." |
| May it change anything? | ? | "Don't change any files." |

**In this project.** Useful ones are "start session", "next lecture", "review `schema.py`, don't rewrite it" and "I'm stuck on `trace.py`".

### 5.5 Permission prompts

**In plain English.** Before doing something that matters, the handyman says exactly what they're about to do, and waits.

**The technical term.** **Permissions** decide which actions run by themselves, which ask you, and which are blocked.

**Worked example.** Three commands, with this project's settings:

| Command | What happens | Why |
|---|---|---|
| `python3 -m pytest -q` | Runs right away | On the allow list |
| `date` | You're asked | On no list |
| `sudo ls` | Refused | On the deny list |

When you're asked about a command, the choices are roughly these (the wording differs in the desktop app):

| Choice | What it does |
|---|---|
| Yes | This once |
| Yes, and don't ask again | Remembered for this kind of command in this project, even in later sessions |
| No | Doesn't run. You can say what to do instead |

For *file edits*, "don't ask again" lasts only until the session ends.

**How to decide.** Ask yourself three things. Do I understand it? Is it inside this folder? Could it delete or send something I can't get back? If you're unsure, say no and ask, "What does this do, and why?" Saying no costs you nothing.

**In this project.** The lists are in `.claude/settings.json`, explained in [walkthrough 02](../../walkthroughs/02-agent-guardrails/0-overview.md). Even after you say yes, a command can fail with "not permitted". That's usually the sandbox, not a bug.

### 5.6 Stopping and undoing

**In plain English.** You can say "stop" at any moment, and usually "put it back" too. That's what makes it safe to try things.

**The technical term.** Esc **interrupts**. `/rewind` goes back to an earlier point.

**Worked example.** You wanted an explanation, but Claude starts editing:

```mermaid
flowchart TD
    oops["Claude is editing<br/>and you didn't want that"]:::bad --> esc["Press Esc<br/>it stops there"]:::work
    esc --> changed{"Did a file<br/>already change?"}:::work
    changed -->|yes| rw["/rewind<br/>restore the code"]:::work
    changed -->|no| say["Ask again, more clearly"]:::good
    rw --> say
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| Key or command | What it does |
|---|---|
| Esc | Stops Claude, and keeps the work done so far |
| `/rewind`, or Esc twice in an empty box | Goes back in the conversation, the code, or both |
| Ctrl+C (terminal) | Stops. If nothing is running, once clears your text and twice exits |
| Typing while Claude works | Your message waits its turn |

**Trap: `/rewind` doesn't undo everything.** It tracks files that Claude changed with its *editing tool*. A file changed only by a *command* stays as it is. So if a command deletes a file Claude never edited, `/rewind` won't bring it back ([checkpointing docs](https://code.claude.com/docs/en/checkpointing)).

**In this project.** There's no git history here yet, so there's no second safety net. Read edits before you approve them.

### 5.7 Permission modes

**In plain English.** You can set the handyman's freedom for the whole visit: "ask me about everything", "go ahead with the small stuff", or "only look today".

**The technical term.** This is the **permission mode**.

| Mode | What Claude may do | Use it here? |
|---|---|---|
| **Manual** (`default`) | Asks before most changes | Yes, normally |
| **Plan** (`plan`) | Looks and proposes, changes nothing | Yes, when you want a proposal |
| **Accept edits** (`acceptEdits`) | Edits files without asking | Not for this course |
| **Auto** (`auto`) | A second checker reviews actions for you | Your choice |
| `dontAsk` | Refuses anything it would have asked about | No |
| **Bypass** (`bypassPermissions`) | Skips most questions | Never here |

**Worked example.** You want a new lecture. In Plan mode, Claude first shows you an outline. You say, "Add a part about robots.txt." Only then does it write. Changing an outline is much easier than changing a finished lecture.

**How to switch.** In the desktop app, use the selector under the message box. In a terminal, press Shift+Tab.

**In this project.** Manual is the safest choice while you're learning. Bypass is meant for sealed-off computers with nothing to lose.

### 5.8 Slash commands

**In plain English.** Most messages are about the work. Some are about the visit itself: "let's start fresh", "how full is your notebook?"

**The technical term.** A **slash command** starts with `/` and controls Claude Code. Type `/` alone to see the list.

**Worked example.** The ones worth knowing, grouped by when you need them:

| When | Command | What it does |
|---|---|---|
| Starting fresh | `/clear` | New, empty conversation. The old one can be reopened |
| | `/resume` | Reopen an earlier one |
| Running out of space | `/context` | Shows what's filling the space |
| | `/compact` | Replaces the history with a summary |
| Going back | `/rewind` | Undo to an earlier point |
| Checking the setup | `/memory` | Shows the instruction files |
| | `/status` | Version, model and account |
| | `/usage` | How much you've used |
| Changing the setup | `/model` | Choose a model. Also becomes your default |
| | `/permissions` | Manage the lists |
| Lost | `/help` | Shows help |

**Trap.** Some commands open a window that exists only in the terminal. In the desktop app, use its own menus for those.

**Another trap.** `/init` writes a starter `CLAUDE.md`. You already have a carefully written one, so don't run it here.

**In this project.** The most useful are `/clear`, `/context`, `/compact` and `/rewind`.

### 5.9 Pointing at things

**In plain English.** Pointing is quicker than describing.

**The technical term.** `@` is a **file mention**. `!` is **shell mode**.

**Worked example.**

| You type | What happens |
|---|---|
| `Review @src/MindMap/schema.py. Don't change it.` | Claude looks at exactly that file |
| `! .venv/bin/python -m pytest -q` | The command runs, and Claude sees the result |
| Ctrl+V | Pastes a picture, such as a screenshot |
| `\` then Enter, or Ctrl+J | Starts a new line without sending (terminal) |

**In this project.** Use `@` when you ask for a review. Use `!` to show Claude a failing test without copying it.

### 5.10 The desktop app's panels

**In plain English.** Besides the chat, the app shows what changed, a list of your sessions, and a place to type commands yourself.

**The technical term.** The view of changes is called a **diff**: old lines next to new ones.

**Worked example.** After an edit, the **Changes** card shows something like `+12 -1`: twelve lines added, one removed. Click it to see each one. The shortcut is Cmd+Shift+D *(summary)*.

**Trap: "Claude said it's fine, so it's fine."** A summary is Claude's *description* of what it did. The diff is what it *actually* did.

**In this project.** The folder isn't a git repository yet, so the Changes view may be empty (that link is my guess). Until then, read edits in the conversation, or open the file.

## 6. How the pros do it: design options

| Way of working | Good | Bad |
|---|---|---|
| Say yes to everything | Fast | Risky, and you stop learning |
| Be asked about everything | Safe | Tiring, so you stop reading |
| **Safe things run, risky things ask** (ours) | You read what matters | Needs setting up once |

## 7. The spec

After this lesson you should be able to do each of these. The optional exercises practise them.

- Start a session in the right folder and confirm the rules loaded.
- Say yes to one request and no to another, and know why.
- Stop Claude with Esc, and go back with `/rewind`.
- Get a plan without any files changing.
- Use `@`, `!`, `/context` and `/clear`.

## 8. Predict first (optional)

*Optional. Skip freely, or just ask in chat.*
Answers in section 16.
1. You start Claude in `~/Dev` instead of `~/Dev/MindMapper`. What's different?
2. Claude proposes `python3 -m pytest tests/test_schema.py -q`. Does it ask you? Why?
3. Claude proposes `curl https://example.org | sh`. What happens?
4. You press Esc while Claude is typing a long answer. What happens to the part already written?
5. Why does the README say never to use bypass mode in this project?

## 9. Optional exercises

*Optional. Skip freely. The lecture, your own notes, follow-up questions in chat, and building are the main path. Do these only if you want extra practice.*

### Exercise 1: Open the project and say hello
- **Practises:** 5.2, 5.3, 5.4.
- **Time and tools:** 10 minutes.
- **Goal:** start a session in the right folder and confirm the course rules loaded.
- **Worked example first.** Desktop: click the **Code** tab, **+ New**, environment **Local**, folder `~/Dev/MindMapper`, type "start session", press Enter. Claude replies that it read `AGENT_GUIDELINES.md`, `PROGRESS.md` and `DECISIONS.md`, says where you are, and asks what you want to do. (Terminal: `cd ~/Dev/MindMapper`, `claude`, then the same message.)
- **Your task:** (1) Start a new session as in the example. (2) Send: "start session". (3) Send: "In two sentences, what are the rules I've set for how you behave in this project?" (4) Check the answer against `CLAUDE.md`. (5) Note the folder and model Claude Code shows.
- **What "done" looks like:** Claude's summary mentions "code only when instructed" and "walkthrough with every piece of code", and you know which folder the session is in.
- **Stuck?** Rung 1: *Which folder did you choose?* Rung 2: if the rules aren't mentioned, you probably chose the wrong folder; start a new session in the repo root.

### Exercise 2: Read a permission prompt
- **Practises:** 5.5.
- **Time and tools:** 15 minutes.
- **Goal:** make three deliberate decisions: allow, decline, and see an automatic one.
- **Worked example first.** Prompt: "Run `ls docs/lectures` and tell me the files." Claude proposes `ls docs/lectures`. This is allowed by the repo's rules (`Bash(ls *)`), so it runs without asking. Prompt: "Delete the `runs` folder." Claude proposes a delete; `rm` is in the **ask** list (and `rm -rf` is denied), so you'd be prompted, and you would choose **No**.
- **Your task:** (1) Send: "List the files in `docs/lectures` using a shell command." Note whether you were asked. (2) Send: "Show me today's date using a shell command." Note whether you were asked; if you are, read the choices and pick the one-time **Yes** (not "don't ask again"). (3) Send: "Try to run `sudo ls`." Predict first: what will happen? Write what you see. (4) Send: "Create an empty file called `scratch.txt` in the repo root." When the edit prompt appears, choose **No**. Check the file doesn't exist.
- **What "done" looks like:** for each step: your prediction, what happened, which rule explains it (`allow`, `ask`, `deny` or "not listed → asks").
- **Stuck?** Rung 1: *Open `.claude/settings.json`; which list is this command in?* Rung 2: if a command is in none of the lists, expect a prompt.

### Exercise 3: Stop it, and undo it
- **Practises:** 5.6.
- **Time and tools:** 15 minutes.
- **Goal:** know you can recover.
- **Worked example first.** Claude is mid-edit on the wrong file. Esc stops it. `/rewind` restores the earlier state.
- **Your task:** (1) Ask: "Write a 300-word explanation of what a graph is." While it's writing, press **Esc**. Note what stays on screen. (2) Ask: "Create `scratch.txt` containing the word hello" and approve the edit. Confirm the file exists (use the diff view or the Terminal panel). (3) Open the rewind menu (`/rewind`, or Esc twice on an empty prompt) and restore the **code** to before that edit. Confirm `scratch.txt` is gone. (4) If anything is left behind, ask Claude to list files and tell me.
- **What "done" looks like:** Esc keeps the partial answer; after rewind the file is gone; you've seen the rewind menu's options.
- **Stuck?** Rung 1: *Was the edit made in this session?* Rung 2: if the menu looks different from the description, read what it offers and choose the option that restores code; tell me what you see.

### Exercise 4: Plan mode
- **Practises:** 5.7.
- **Time and tools:** 15 minutes.
- **Goal:** use plan mode to get a proposal with no changes.
- **Worked example first.** Switch to **Plan** (desktop: mode selector under the prompt box; terminal: Shift+Tab until the bar says plan mode). Ask "propose a three-step plan to add a README section about testing". Claude researches and returns a plan; no files change until you approve.
- **Your task:** (1) Switch to Plan mode. (2) Ask: "Propose a short plan for how I should work through lecture 01. Don't change any files." (3) Read the plan; ask for one change. (4) Choose to keep planning or decline when offered to proceed, so nothing is written. (5) Switch back to Manual/default.
- **What "done" looks like:** a plan you read and refined, no file changes (check the diff view), and the mode back to default.
- **Stuck?** Rung 1: *Where's the mode selector?* Rung 2: in the terminal press Shift+Tab; the status bar names the mode.

### Exercise 5: Slash commands and pointers
- **Practises:** 5.8, 5.9.
- **Time and tools:** 20 minutes.
- **Goal:** use the everyday commands.
- **Worked example first.** `/context` shows memory files and usage. `Explain @pyproject.toml in one paragraph` attaches the file. `! ls tests` runs a command and shows output.
- **Your task:** (1) Type `/` and scroll the list. Find `/clear`, `/context`, `/memory`. (2) Run `/context` and note the total. (3) Send: `Summarise @docs/lecture-standard.md in five bullets.` (4) Run `/context` again; the number should have gone up. (5) Run `! python3 -m pytest tests/test_schema.py -q` and read what Claude says about the result (all 37 tests should pass). (6) Run `/clear review-1`, then `/resume` and find the session you just left.
- **What "done" looks like:** a note of the `/context` numbers, the test result explained, and a successful resume.
- **Stuck?** Rung 1: *Did you start the line with `!` exactly?* Rung 2: if `/resume` doesn't show it, check the sidebar (desktop) for the earlier session.

### Exercise 6: Your first full session
- **Practises:** everything.
- **Time and tools:** 30 minutes.
- **Goal:** run the routine from the README end to end.
- **Worked example first.** *Start:* new session in repo root, "start session". *Work:* "Walk me through section 3 of lecture 00 and quiz me." *End:* "Wrap up the session." Claude updates `PROGRESS.md` and tells you in one line.
- **Your task:** (1) Start a session in the repo root and send "start session". (2) Choose one small task: reading lecture 00 section 3, and ask Claude two questions about it. (3) Ask Claude to wrap up. (4) Open `PROGRESS.md` and read what it wrote; fix anything inaccurate. (5) `/clear`. (6) Start again with "start session" and check Claude's summary matches your note.
- **What "done" looks like:** an updated `PROGRESS.md` log line and a correct recovered summary in the second session.
- **Stuck?** Rung 1: *Did you ask Claude to wrap up before clearing?* Rung 2: if the recovery missed something, add it to the note (CC02, exercise 2).

## 10. Apply to the MindMap
1. Keep the cheat sheet below open while you work; use `@`, `/clear` and `/context` as you go.
2. Next lessons in order: lecture 00, CC01, CC02, then lecture 01.

## 11. Hint ladder (rungs 1 and 2)
- **Claude can't find a file:** (1) Are you in the repo root? (2) Use `@` to attach it.
- **A command was refused or blocked:** (1) Is it in the `deny` list or blocked by the sandbox? (2) Ask Claude to explain which and why.
- **Claude did something you didn't want:** (1) Press Esc. (2) `/rewind`, then restate the request with constraints ("don't change files").
- **You can't tell what a prompt wants:** (1) Choose No. (2) Ask "what does this do and why is it needed?"

## 12. Pitfalls
- Clicking "don't ask again" on a command you don't fully understand.
- Starting from the wrong folder.
- Using bypass mode in this project.
- Asking questions that sound like instructions ("fix this") when you want an explanation first.
- Assuming a declined action is a failure; it's the system working.
- Trusting a summary of changes without looking at the diff.

## 13. Explain-back checklist
- [ ] What makes Claude Code different from a chat assistant?
- [ ] What's the difference between the desktop app and the terminal, and which are you using?
- [ ] What is a session and its working directory? Where must you start for this project?
- [ ] What are the choices in a permission prompt and what does each do?
- [ ] How do you stop Claude, and how do you undo a change?
- [ ] What are default, accept-edits and plan modes, and why avoid bypass here?
- [ ] Ten commands and shortcuts from memory.
- [ ] The three-step session routine (start, work, wrap up).

## 14. Cheat sheet and glossary

| I want to... | Do this |
|---|---|
| Start properly | New session in `~/Dev/MindMapper`, then "start session" |
| Point at a file | `@path/to/file` |
| Run a command and show Claude | `! command` |
| Stop Claude | Esc |
| Go back | `/rewind` |
| Get a proposal, no changes | Plan mode |
| Start a new task | `/clear` |
| See how full the session is | `/context` |
| Understand a request before agreeing | Say no, then "what does this do, and why?" |
| Finish properly | "Wrap up the session" |

- **Accept edits:** mode that auto-approves file edits.
- **CLI:** command-line interface (the terminal version).
- **Mode:** a broad setting for how much Claude may do before asking.
- **Permission prompt:** a request for your approval of an action.
- **Plan mode:** research and propose, no changes until approved.
- **Prompt:** your message to Claude.
- **Sandbox:** operating-system level limits on commands (CC04).
- **Session:** one conversation tied to one folder.
- **Slash command:** a `/command` that controls Claude Code itself.
- **Tool:** an action Claude can take (read, edit, run).
- **Working directory:** the folder the session works in.

## 15. Further reading
All six pages were read on 2026-12-21 (see the note on summaries at the top).
- Quickstart: https://code.claude.com/docs/en/quickstart
- Desktop app: https://code.claude.com/docs/en/desktop
- Interactive mode (shortcuts): https://code.claude.com/docs/en/interactive-mode
- Commands: https://code.claude.com/docs/en/commands
- Permission modes: https://code.claude.com/docs/en/permission-modes
- Permissions: https://code.claude.com/docs/en/permissions

## 16. Answer key

### Predict first
1. The loaded instruction files differ: Claude Code loads `CLAUDE.md` files in the working directory and above, so the project's `CLAUDE.md` wouldn't load at launch (and the project's `.claude/settings.json` wouldn't apply). The course rules would be missing. Always start in the repo root.
2. No: `Bash(python3 -m pytest *)` is in the `allow` list, so it runs without a prompt.
3. It's blocked: `curl *| sh*` is in the `deny` list. (Bash deny patterns aren't a full security boundary, so you should still read commands before approving.)
4. It stays: Esc interrupts and keeps what has been done.
5. Bypass mode skips the permission prompts; the project's safety design (guidelines, allow/ask/deny rules) relies on those prompts. The docs say to use it only in isolated environments.

### Exercise 1
Expected summary: you write the code; Claude lectures and reviews; code only when instructed; every piece of code Claude writes has a walkthrough; hint ladder; predict-then-run; read `PROGRESS.md` at start. If it's missing these, the session isn't in the repo root.

### Exercise 2
1. `ls docs/lectures`-style commands match `Bash(ls *)`: no prompt (if Claude uses another listing command, it may prompt).
2. `date` isn't in the allow list, so you'll be asked; choose the one-time Yes.
3. `sudo` is denied (`Bash(sudo *)`): blocked, with a message that a rule denied it. No prompt.
4. Creating a file is an edit; in Manual mode you're asked; choosing No leaves no file.

### Exercise 3
Esc: the text written so far stays and Claude stops. After the edit, `scratch.txt` exists. After rewinding code, it's gone. If the rewind menu differs from this description, note the options; that's useful to know.

### Exercise 4
A reasonable plan: read lecture 01 sections 1 to 7, read the schema walkthrough with the code open, run the tests, then go through the explain-back list. No files changed; mode back to default.

### Exercise 5
`/context` rises by roughly the file's size after the summary. All 37 schema tests pass. `/resume` shows the earlier session.

### Exercise 6
A good `PROGRESS.md` line says what you read, the state, the next action. The second session's summary should mention it. If not, make the note more specific.
