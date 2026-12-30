# Walkthrough 18: the first real page

*Before this: [Walkthrough 17, the tests for verify and merge](../17-verify-merge-tests/0-overview.md) · After this: [Walkthrough 19, choosing a model](../19-model-choice/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It shows how to try our tools on one real Wikipedia page with a real model, and what to look for. The code behind it is explained in three short parts, which you can read before or after.

## Why now?

Everything we've built so far was tested with pretend websites and pretend answers. Section 05 left one important question open: how carefully does a real model copy its quotes? One page will tell us a lot, and it costs well under a dollar. (It cost 21 cents with Opus. The command now uses Sonnet unless you say otherwise.)

There's no agent yet. *You* choose the page. The small command `one_page` then runs the tools one after the other:

```mermaid
flowchart TD
    url["An address<br/>that you choose"]:::input --> get["<b>fetch</b> and <b>read</b><br/>free"]:::work
    get --> price["Shows what a question<br/>would cost at most"]:::good
    price --> q{"Did you add<br/>--ask-model?"}:::work
    q -->|no| stop["Stops here.<br/>Nothing was spent"]:::good
    q -->|yes| ask["<b>extract</b><br/>costs money"]:::work
    ask --> check["<b>verify</b><br/>free"]:::work
    check --> show["Shows what was kept,<br/>and what was thrown out"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

## Step 1: get the page (free)

Run this in your own terminal, in the project folder. Claude Code's commands can't reach Wikipedia from here.

```bash
.venv/bin/python -m MindMap.one_page "https://en.wikipedia.org/wiki/Smart_grid" --topic "AI in energy"
```

It makes two requests to Wikipedia: one for `robots.txt`, and one for the page. Then it tells you the length of the text, where it's saved, and the most that a question could cost.

## Step 2: read it yourself

Open the text file that it names. Read it, and write down the five or so ideas that you'd want on a map about AI in energy. Do this *before* you ask the model. Afterwards, whatever the model says will look reasonable, and you won't notice what's missing.

## Step 3: sign in to the Claude API

The API has its own account, separate from claude.ai, in the [Claude Console](https://platform.claude.com). It needs credit on it. The smallest amount that you can buy is 5 dollars. Some claude.ai plans (Max, Ultra and Team) include monthly API credits that you can claim instead.

There are two ways to sign in. You need only one.

- **With your browser.** Install Anthropic's tool with `brew install anthropics/tap/ant`, then run `ant auth login`. There's no key to look after.
- **With a key.** Create one in the Console, copy `.env.example` to `.env`, and put the key in there yourself. Nothing reads that file automatically, so load it in the terminal where you'll run the command: `set -a; source .env; set +a`.

Never paste a key into a chat.

## Step 4: ask the model (costs money)

This is the same command, with one more word:

```bash
.venv/bin/python -m MindMap.one_page "https://en.wikipedia.org/wiki/Smart_grid" --topic "AI in energy" --ask-model
```

It can take a minute or more, because the model thinks before it answers.

If you run it again, you get the saved answer for free. A new question is only asked if something in it changes, such as the topic or our instructions.

## Step 5: judge the result

Look at these three things, in this order:

1. **THROWN OUT.** For each quote, search for a few of its words in the text file. Did the model invent it? Then our check did its job. Or is it nearly right, with a changed comma? Then our check may be too strict, and we should talk about it.
2. **Compare with your notes.** What's missing? What shouldn't be there?
3. **Meaning against quote.** Does the quote really say what the meaning says? This is the mistake that no code can catch.

If there are only a few cards, that isn't necessarily wrong. The page is about smart grids, and it may say little about AI. You can ask again with `--topic "smart grids"` to see how the same page looks for a closer topic. That's a new question, so it costs money again.

## If something goes wrong

The last line of a long error is the one that matters.

| What the last line says | What it means |
|---|---|
| `Could not resolve authentication method` | You aren't signed in, or `.env` wasn't loaded in this terminal |
| `credit balance is too low` | The account in the Console has no credit |
| `This question could go over max_usd` | Our own limit stopped it. Nothing was spent |
| `Unfinished answer: stop_reason is 'max_tokens'` | The answer was cut off. It did cost money. Raise `max_tokens` in the config |
| `No readable text`, or `Status ... instead of 200` | The page couldn't be read. Nothing was spent |

## The parts

| Part | What it explains |
|---|---|
| [1. The settings](1-the-settings.md) | `config/MindMap.toml`, and how `config.py` reads and checks it |
| [2. The command](2-the-command.md) | `one_page.py`, and how it keeps you from spending by accident |
| [3. The tests](3-the-tests.md) | What the 19 tests promise |

To try other models, see [choosing a model](../19-model-choice/0-overview.md).

## What this doesn't prove

One page is one page. If it goes well, we know that the pieces fit together with a real website and a real model. We don't know yet how it does on average. That's what the answer key in section 09 is for.
