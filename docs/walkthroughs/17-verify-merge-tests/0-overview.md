# Walkthrough 17: the tests for verify and merge

*Before this: [Walkthrough 16, the code of merge](../16-merge/0-overview.md) · After this: [Walkthrough 18, the first real page](../18-first-page/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It covers `tests/test_verify.py` and `tests/test_merge.py`. The tests are explained in two parts. Read [lecture 05](../../lectures/05-verify-and-merge/0-overview.md) first.

## What are we testing?

In section 04, the tests needed a stand-in for the model. Here, they don't. `verify` and `merge` are plain code, so the tests can run the real thing from beginning to end. That makes these the most trustworthy tests we've had so far.

Each test does the same three things: it prepares cards, runs our code, and looks at what comes out, at the saved file, or at the diary.

Two kinds of mistakes can happen here, and there are tests for both:

```mermaid
flowchart TD
    a["A card, or two names"]:::input --> b["<b>Our code decides</b>"]:::work
    b --> c["Too strict:<br/>something good is lost,<br/>or left apart"]:::bad
    b --> d["Right"]:::good
    b --> e["Too loose:<br/>something false gets in,<br/>or is joined"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

If you only test one side, you can pass by being extreme. A `verify` that rejects *everything* never lets in a false quote. So almost every rule has a test for what must pass, and one for what must not.

## The parts

| Part | Tests |
|---|---|
| [1. The tests for verify](1-verify-tests.md) | 33 |
| [2. The tests for merge](2-merge-tests.md) | 23 |

## Running them

```bash
.venv/bin/python -m pytest tests/test_verify.py tests/test_merge.py -q
```

All 56 pass. To check the tests themselves, I made 40 changes to the two files that should break something. The first time, 37 were noticed. Two showed that a test was missing something, and I made those tests stricter. The third showed that a line of code was more careful than it needed to be, so I simplified it. The failure messages that you'll see in the two parts are real. They come from these broken versions, and I've shortened the long ones.

## What a green result doesn't tell you

- **How a real model behaves.** I wrote all the cards. A real model may make mistakes that I didn't think of.
- **Whether we lose too many good cards.** The tests show that the rules work as described. Whether the rules are too strict for real pages is a different question. The `rejected` list of the first real page will tell us.
- **Whether definitions fit their quotes.** Neither the code nor the tests look at that.

**Next:** [Part 1, The tests for verify](1-verify-tests.md)
