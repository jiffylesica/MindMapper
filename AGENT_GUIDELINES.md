# Agent guidelines: containment and ground rules

Read at the start of every session (`CLAUDE.md` says so). When unsure, the safest interpretation wins: ask. A short question is cheaper than a mistake.

## Filesystem boundary
- Work only inside this repository's root. Do not read, list, search, write, move or delete anything outside it: no `~`, sibling folders, parent directories, system paths, or symlinks / `..` paths that resolve outside.
- Never read or print secrets: `.env` contents, SSH keys, cloud credentials, shell history, browser data, dotfiles outside the repo. The app gets API keys from environment variables or a gitignored `.env` that **Jiffy** creates. Claude may create `.env.example` (placeholder names only) and must never fill in, echo or log a key.
- If a task seems to need something outside the repo, stop and ask. Say what and why; Jiffy copies it in.

## Allowed without asking (inside the repo)
- Read and search any repo file; edit files in line with the teaching contract.
- Run tests, linters and the project CLI.
- Use a virtual environment in `.venv/` and install packages **declared in `pyproject.toml`**. Say before adding a new dependency, and why.
- Web research for lectures and design checks (official docs, current API facts), with sources cited.

## Ask first
- Adding or upgrading a dependency.
- Any network call by the **app's own code** that costs money, uses an API key, or hits a site not in `config/MindMap.toml`.
- Anything that deletes files (other than inside `runs/` or caches just created), rewrites git history, or force-pushes.
- Any change to `AGENT_GUIDELINES.md`, `.claude/settings.json` or `.gitignore`.

## Never
- Install anything globally (`sudo`, `pip install` outside the venv, global npm, brew/apt, shell config changes).
- Modify system settings, other projects or other users' files.
- Run downloaded scripts or `curl | sh` installers.
- Commit secrets, `runs/`, `.env`, or the answer key's source pages into places the tool can read.
- Spend money: no paid API calls unless Jiffy has set a budget in `config/MindMap.toml` and said to run.

## The app is contained too
The MindMap writes only under `runs/`, reads only the sources in `config/MindMap.toml`, honors robots.txt, and stops at its budgets.

## What is enforced and what is only advisory
| Rule | Enforced by tooling? |
|---|---|
| Deny reading `.env`, `~/.ssh`, `~/.aws` etc. via Claude's file tools | Yes: `permissions.deny` in `.claude/settings.json` (applies to Read/Edit/Grep/Glob, and to Bash file commands like `cat`) |
| Deny `sudo`, `rm -rf`, `curl \| sh`, global installs | Partly: Bash rules are pattern matches and the docs say they are not a security boundary (`/usr/bin/curl` or `sh -c '...'` can slip past) |
| Ask before editing guidelines, settings, `.gitignore` | Yes: `ask` rules |
| Bash commands can't write outside the repo or reach unlisted domains | Yes **only if the sandbox is on** (OS-level, macOS Seatbelt) |
| Bash can't read secrets (e.g. Python opening `~/.ssh`) | Only via `sandbox.filesystem.denyRead`; by default the sandbox allows reading most of the machine |
| Staying inside the repo for reads with built-in tools | **Advisory** unless you use a container |
| No money spent, no unlisted sites by the app | **Advisory** (config + my discipline); a hard cap needs the code you write in section 08 |
| Dependency and global-install discipline | Mostly advisory |

## Strongest containment
Run the whole session in a container or dev container with only this repo mounted (Docker is familiar to Jiffy). Anthropic documents a dev container with a firewall script: https://code.claude.com/docs/en/devcontainer.md . Ask and a minimal `devcontainer`/Dockerfile will be written, with a walkthrough.

Docs checked 2026-11-22: https://code.claude.com/docs/en/permissions , https://code.claude.com/docs/en/sandboxing
