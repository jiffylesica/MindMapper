# Walkthrough 13: the extraction code

*Before this: [Lecture 04, Extraction](../../lectures/04-extraction/0-overview.md) · After this: [Walkthrough 14, the tests for extraction](../14-extract-tests/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It explains what `src/MindMap/tools/extract.py` does and how its pieces fit together. The code itself is explained in three short parts. Read [lecture 04](../../lectures/04-extraction/0-overview.md) first, because it explains *why* we do all this.

## What the file does

One clean page goes in. A list of concepts, people and links comes out, each with the sentence it was taken from. A model does the reading. Everything around it is ordinary code.

The file has four pieces. Three of them are preparation, and the fourth puts them to work:

```mermaid
flowchart TD
    inst["<b>SYSTEM_PROMPT</b><br/>what we want"]:::input --> build["<b>build_request</b><br/>writes the question"]:::work
    forms["<b>The forms</b><br/>what an answer looks like"]:::input --> build
    build --> extract["<b>extract</b><br/>asks, checks, saves"]:::work
    extract <-->|"asks through"| wrapper["call_llm<br/>section 02"]:::work
    forms --> extract
    extract --> out["An Extraction,<br/>saved in extracted/"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Notice that the forms are used twice: once to describe the answer we want, and once to check the answer we get.

## The parts

| Part | What it explains |
|---|---|
| [1. The instructions](1-the-instructions.md) | Every line we say to the model, and why it's there |
| [2. Writing the request](2-writing-the-request.md) | How the instructions, the page and the form become one question |
| [3. Asking and checking](3-asking-and-checking.md) | What happens to the answer, and a complete example to run yourself |

The forms (`FoundConcept` and the others) were there before, so they're explained in [part 1 of the tests walkthrough](../14-extract-tests/1-forms-and-stand-in.md).

If you only have time for one part, take the first. The code in parts 2 and 3 could look much the same in another project. The instructions are what makes this one ours.

## Does it work?

All 19 tests pass:

```bash
.venv/bin/python -m pytest tests/test_extract.py -q
```

I also made 16 mistakes in the code on purpose, to see if the tests would notice. Two slipped through at first. In one of them, `extract` forgot to tell `call_llm` how much had been spent already. That would have quietly weakened your budget, so I made that test stricter. All 16 are caught now.

**What we still don't know** is whether the *instructions* are any good. A pretend model gives the same answer whatever we say to it. Only a real one can tell us, and that needs an API key. [Part 5 of the lecture](../../lectures/04-extraction/5-is-it-any-good.md) describes how to judge the result.

**Next:** [Part 1, The instructions](1-the-instructions.md)
