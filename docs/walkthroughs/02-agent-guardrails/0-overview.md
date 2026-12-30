# Walkthrough 02: agent guardrails

*Before this: [Walkthrough 01, project setup](../01-project-setup/0-overview.md) · After this: [Lecture 01, The ontology schema](../../lectures/01-ontology-schema/0-overview.md) · [Reading guide](../../README.md)*

Covers `.claude/settings.json` and `AGENT_GUIDELINES.md`. Facts were checked on 2026-12-21 against the Claude Code docs on [permissions](https://code.claude.com/docs/en/permissions), [sandboxing](https://code.claude.com/docs/en/sandboxing) and the [sandbox reference](https://code.claude.com/docs/en/sandbox-reference). A helper read long pages partly as summaries. Items confirmed only that way are marked *(summary)*.

In the flowcharts, blue is a request, purple is a check, green means it goes ahead and red means it's stopped.

## 1. Purpose and big picture

### The whole idea in one minute

A builder is working in your house. You protect yourself in three ways:

1. **A sheet of house rules.** "Please stay out of the bedroom." A good builder follows it, but it's only paper.
2. **A doorkeeper with a list.** Some requests go straight through. For others the doorkeeper phones you. Some are always refused.
3. **Locked doors.** Even if the doorkeeper misses something, a locked door stays shut.

Claude is the builder.

```mermaid
flowchart TD
    want["Claude wants<br/>to run a command"]:::input --> deny{"On the<br/>deny list?"}:::work
    deny -->|yes| stop["Refused"]:::bad
    deny -->|no| ask{"On the<br/>ask list?"}:::work
    ask -->|yes| you{"You decide"}:::work
    ask -->|no| allow{"On the<br/>allow list?"}:::work
    allow -->|no| you
    allow -->|yes| run["Runs, inside<br/>the locked doors"]:::good
    you -->|no| stop
    you -->|yes| run
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

(This shows Manual mode, where anything on no list is asked about.)

| In the house | In the repo | Can it be ignored? |
|---|---|---|
| The sheet of rules | `AGENT_GUIDELINES.md` | Yes. It's a request |
| The doorkeeper's lists | `permissions` in `.claude/settings.json` | Not by Claude, but there are gaps |
| The locked doors | `sandbox` in the same file | No, for the commands it covers |

These files don't belong to the MindMap app. They control the *assistant* helping you build it.

**A real example from this project.** On 2026-12-21, Claude tried to run a long script that contained `rm -rf` to tidy up a temporary folder. The deny list refused the *whole* script. Claude had to do it another way.

## 2. Block by block

### First, how to read a rule

Every rule has the same shape: an action, then what it applies to.

| Rule | Read it as |
|---|---|
| `Bash(git status)` | Running exactly `git status` |
| `Bash(ls *)` | Running `ls`, with anything after it or nothing |
| `Edit(.gitignore)` | Changing this file |
| `Read(.env)` | Reading a file called `.env`, in any folder *(summary)* |
| `Read(~/.ssh/**)` | Reading anything inside `.ssh` in your home folder |

`*` stands for "anything". `~` is your home folder. "Bash" means a typed command.

**The lists are checked in a fixed order: deny, then ask, then allow.** The first match wins. So if a command is on both the allow and deny lists, it's refused.

The file is one JSON object, wrapped in an outer `{` and `}`. Inside are two parts: `permissions` and `sandbox`.

### Group 1: what may go straight through?

```json
  "permissions": {
    "defaultMode": "default",
    "allow": [
      "Bash(python3 -m pytest *)",
      "Bash(.venv/bin/python *)",
      "Bash(.venv/bin/pytest *)",
      "Bash(.venv/bin/ruff *)",
      "Bash(.venv/bin/MindMap *)",
      "Bash(uv run *)",
      "Bash(ls *)",
      "Bash(git status)",
      "Bash(git diff *)",
      "Bash(git log *)"
    ],
```

- `"defaultMode": "default"` is Manual mode: anything not listed is asked about.
- The list covers everyday, low-risk work: running tests, checking style, listing files, and *looking* at git without changing anything.
- **Why this way.** The rejected alternative is a mode that approves far more on its own. That would be faster, but you'd see less.
- **Trap: two of these are wide.** `Bash(.venv/bin/python *)` runs *any* Python, and `Bash(uv run *)` runs almost any command. Python can delete files too. That's one reason we also need the locked doors.

### Group 2: what needs your yes?

```json
    "ask": [
      "Edit(AGENT_GUIDELINES.md)",
      "Edit(.claude/settings.json)",
      "Edit(.gitignore)",
      "Bash(uv add *)",
      "Bash(uv sync *)",
      "Bash(git push *)",
      "Bash(git reset *)",
      "Bash(rm *)"
    ],
```

| Rules | Why you're asked |
|---|---|
| `Edit(...)` on three files | They set the rules. Claude shouldn't loosen its own rules unnoticed |
| `uv add`, `uv sync` | New software enters the project |
| `git push`, `git reset`, `rm` | Hard to take back |

- **Why this way.** The rejected alternative is denying these. But you do need them sometimes, just not by surprise.
- **Trap.** `Edit(...)` rules are about Claude's editing tool. A Python script can still change a file. The sandbox covers part of that gap.

### Group 3: what is never allowed?

```json
    "deny": [
      "Read(.env)",
      "Edit(.env)",
      "Read(~/.ssh/**)",
      "Read(~/.aws/**)",
      "Read(~/.config/gcloud/**)",
      "Read(~/.zsh_history)",
      "Read(~/.bash_history)",
      "Bash(sudo *)",
      "Bash(rm -rf *)",
      "Bash(curl *| sh*)",
      "Bash(curl *| bash*)",
      "Bash(wget *)",
      "Bash(pip install *)",
      "Bash(pip3 install *)",
      "Bash(npm install -g *)",
      "Bash(brew *)",
      "Bash(git push --force*)",
      "Bash(git push -f *)"
    ]
  },
```

| Rules | What they protect |
|---|---|
| `Read(.env)`, `Edit(.env)` | Your API keys |
| `Read(~/.ssh/**)`, `~/.aws`, `~/.config/gcloud` | Keys to servers and cloud accounts |
| `Read(~/.zsh_history)`, `~/.bash_history` | Old commands, which may contain passwords |
| `sudo` | Full control of your computer |
| `rm -rf` | Deleting whole folders without asking |
| `curl ... \| sh`, `curl ... \| bash`, `wget` | Downloading something, perhaps running it unread |
| `pip install`, `npm install -g`, `brew` | Changing software outside the project |
| `git push --force`, `git push -f` | Overwriting shared history |

- **Why not simply deny your whole home folder?** Because this project is inside it.
- **Trap: these rules match text.** The docs say plainly that command patterns are not a security boundary. `/usr/bin/curl` is the same program as `curl`, but the text is different, so it could slip past.
- **Trap: scripts.** A `Read` rule also covers common commands such as `cat`. But a Python script that opens the file by itself isn't stopped by the rule. A locked door is needed.

### Group 4: the locked doors

*Question: what if something slips past the lists?*

```json
  "sandbox": {
    "enabled": true,
    "failIfUnavailable": true,
    "allowUnsandboxedCommands": false,
    "autoAllowBashIfSandboxed": false,
    "filesystem": {
      "denyRead": ["~/.ssh", "~/.aws", "~/.config/gcloud", "~/.zsh_history"]
    },
    "network": {
      "allowedDomains": ["pypi.org", "files.pythonhosted.org"]
    }
  }
```

A **sandbox** is a fence that the operating system builds around each command. It doesn't read the command's text. It watches what the command actually *does*. So it doesn't matter how the command was written.

| Setting | In plain English |
|---|---|
| `enabled: true` | Put up the fence |
| `failIfUnavailable: true` | If the fence can't go up, don't start *(summary)* |
| `allowUnsandboxedCommands: false` | No retrying outside the fence *(summary)* |
| `autoAllowBashIfSandboxed: false` | Being inside the fence doesn't mean skipping your approval *(summary)* |
| `denyRead` | Commands can't read these places *(summary)* |
| `allowedDomains` | Commands may contact these sites without asking *(summary)* |

By default, commands can write only in the project folder, a temporary folder and a few others. They can still *read* most of your files, apart from places that hold credentials.

The two sites listed are where Python libraries are downloaded from. In Manual mode, a command that wants to reach any other site makes Claude Code ask you.

- **Why this way.** The rejected alternative is a container: a sealed mini-computer. It's stronger, but takes more setting up. This is the lighter first layer.
- **Trap: the fence surrounds commands only.** Claude's own Read, Edit and web tools don't run inside it. They follow the permission lists. So you need both:

| | Permission lists | Sandbox |
|---|---|---|
| Covers Claude's Read and Edit tools | Yes | No |
| Covers what a script does while running | No | Yes |
| Decides by | Matching text | Watching what happens |
| Can ask you first | Yes | For network access |

### Group 5: the house rules

*Question: what about things no tool can check?*

`AGENT_GUIDELINES.md` is written for Claude to read. Its parts are:

| Part | What it says |
|---|---|
| Filesystem boundary | Stay inside this repo. Never read secrets |
| Allowed without asking | Reading, testing, editing within the contract |
| Ask first | New dependencies, paid calls, deleting files, changing the rules |
| Never | Global installs, other projects, spending money without your say-so |
| The app is contained too | MindMap obeys similar limits |
| Enforced or advisory | Which rules have a tool behind them |
| Strongest containment | A container, if you want more |

By itself this is a request, not a lock.

**Trap.** If the two files ever disagree, trust the JSON. The prose must never promise more than the JSON enforces.

### What none of this does

- It doesn't stop Claude reading ordinary files elsewhere on your computer. That's only a written rule.
- It doesn't check whether Claude's code is *good*.
- It doesn't limit the MindMap app when *you* run it. The app needs its own limits (section 08).

## 3. Run it yourself

In a Claude Code session:

1. Ask Claude to run `git status`.
2. Ask Claude to run `sudo ls`.
3. Ask Claude to read `.env`. (Don't put real secrets there just for this test.)

Predict first (optional): which are refused, and by which rule?

Answers:

1. It runs without asking, because it's on the allow list. (It then reports that this isn't a git repository.)
2. Refused by `Bash(sudo *)`.
3. Refused by `Read(.env)`. The rule doesn't match `.env.example`, which is a different name.

## 4. Experiment (optional)

Think these through on paper. Changing the real file is one of the "ask first" actions.

1. If you moved `Bash(rm *)` from `ask` to `deny`, what would change?
2. If you added `Bash(rm *)` to `allow` and left it in `ask`, what would change?
3. If you turned the sandbox off, which protection would vanish?

Answers:

1. Claude could no longer delete anything with `rm`, even with your permission.
2. Nothing. Ask is checked before allow.
3. A script could write outside the project, read your keys, or contact any site. The lists wouldn't notice.

## 5. Explain-back checklist

- [ ] I can say in which order the three lists are checked.
- [ ] I can name one rule that's enforced and one that's only a request.
- [ ] I can explain why matching text isn't a real security boundary.
- [ ] I can say what the sandbox covers that the lists don't, and the other way round.
- [ ] I can say what still isn't protected.
