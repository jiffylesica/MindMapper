# Walkthrough 15: the code of verify

*Before this: [Lecture 05, Verify and merge](../../lectures/05-verify-and-merge/0-overview.md) · After this: [Walkthrough 16, the code of merge](../16-merge/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It explains what `src/MindMap/pipeline/verify.py` does and how its pieces fit together. The code itself is explained in two parts. Read [lecture 05](../../lectures/05-verify-and-merge/0-overview.md) first, because it explains *why* the rules are what they are.

## What the file does

The findings of one page go in. The same findings come out, minus everything that the page doesn't support. No model is asked, and nothing is downloaded.

```mermaid
flowchart TD
    ex["Extraction<br/>what the model wrote"]:::input --> ver["<b>verify</b><br/>goes through every card"]:::work
    txt["The clean text,<br/>from the run folder"]:::input --> ver
    ver <-->|"is this on the page?"| find["<b>find_on_page</b>"]:::work
    find <-->|"cut this text"| cut["<b>split_into_pieces</b>"]:::work
    ver --> ok["VerifiedPage,<br/>saved in verified/"]:::good
    ver --> bad["A list of what was<br/>rejected, and why"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

The two helpers at the bottom right know nothing about cards. They only compare texts. `verify` knows about cards, and leaves the comparing to them. That's why you can try `find_on_page` by itself, with any two texts.

## The parts

| Part | What it explains |
|---|---|
| [1. Finding a quote](1-finding-a-quote.md) | How a text is cut into pieces, and how a quote is found |
| [2. Checking a page](2-checking-a-page.md) | What happens to each card, and how the result is recorded |

Part 1 has the most difficult line of this section, a search pattern. Take your time with that one. The rest is easier.

## Does it work?

```bash
.venv/bin/python -m pytest tests/test_verify.py -q
```

All 33 tests pass. I also broke the code on purpose in 19 ways, to see if the tests would notice. Two got through at first: one version missed quotes at the very end of a page, and one kept the model's words for links. I made the tests stricter, and now they catch both.

**What the first real page showed** (2026-12-30): the model copied all 8 quotes letter for letter. But we threw out two good other names, because the page had them in the plural. That's repaired. One page isn't proof, so keep an eye on the `rejected` list.

**Next:** [Part 1, Finding a quote](1-finding-a-quote.md)
