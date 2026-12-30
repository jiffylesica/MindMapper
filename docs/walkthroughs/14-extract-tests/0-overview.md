# Walkthrough 14: the tests for extraction

*Before this: [Walkthrough 13, the extraction code](../13-extract/0-overview.md) · After this: [Lecture 05, Verify and merge](../../lectures/05-verify-and-merge/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It explains what these tests are for and how they work. The tests themselves are explained in five short parts. Read [lecture 04](../../lectures/04-extraction/0-overview.md) first.

It covers `tests/test_extract.py`, and the forms in `src/MindMap/tools/extract.py`.

## What are we testing, and what not?

Extraction has two halves. One half is the **model**, which reads the page. The other half is **our code**, which asks the question, checks the answer and keeps the records.

These tests are only about our half. That may seem strange, since the reading is the interesting bit. But a real model costs money, needs the internet, and may answer differently each time. A test that sometimes passes and sometimes fails tells you nothing.

So we swap the model for a **stand-in**. The stand-in can't read. Whatever you ask, it gives the answer that the test has prepared. Sometimes that's a good answer, and sometimes it's deliberately broken. Then we look at what our code does with it.

```mermaid
flowchart TD
    test["The test prepares<br/>an answer"]:::input --> fake["<b>The stand-in</b><br/>gives that answer,<br/>whatever it's asked"]:::work
    code["<b>Our code</b><br/>build_request, extract"]:::work <-->|question and answer| fake
    code --> look["The test looks at the question,<br/>the result, the files and the diary"]:::work
    look --> ok["As promised"]:::good
    look --> bad["Not as promised"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

You've seen this before. It's how `call_llm` was tested in section 02.

## The five parts

| Part | What it's about | Tests |
|---|---|---|
| [1. The forms and the stand-in](1-forms-and-stand-in.md) | What everything else uses | |
| [2. Asking](2-asking.md) | Is the question complete and safely packed? | 4 |
| [3. A good answer](3-a-good-answer.md) | Does it become real cards, with a source, on disk? | 4 |
| [4. The diary and the bill](4-diary-and-bill.md) | Can you see later what happened and what it cost? | 3 |
| [5. When it goes wrong](5-when-it-goes-wrong.md) | Does it stop, and leave nothing misleading behind? | 8 |

Read part 1 first. The others can be read in any order.

## Running them

```bash
.venv/bin/python -m pytest tests/test_extract.py -q
```

All 19 pass. Before the code was written, 18 failed, and only the one that guards the forms passed. The code has [its own walkthrough](../13-extract/0-overview.md).

## What a green result will tell you, and what it won't

When all 19 pass, you know that the question is complete, that a good answer is used correctly, that a bad one is refused, and that everything is recorded.

You **don't** know whether:

- **your instructions are any good.** The stand-in never reads them. "Bla bla" would pass.
- **the model finds the right things.** Part 5 of the lecture shows how to find out.
- **the quotes are real.** If the stand-in's quote were "The moon is made of cheese", every test would still pass. I tried it. Checking quotes is section 05's job.
- **the real API accepts our form.** It follows the documented rules, but it has never been sent.

Keep that list in mind when you see 19 green tests. It's easy to feel that extraction "works", when what you know is that *your half* works.

**Next:** [Part 1, The forms and the stand-in](1-forms-and-stand-in.md)
