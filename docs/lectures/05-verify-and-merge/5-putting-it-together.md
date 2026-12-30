# Part 5: Putting it together

*Lecture 05 · [Overview](0-overview.md) · Previous: [Part 4](4-what-we-keep.md)*

**The question for this part:** what exactly did we build?

Parts 1 to 4 gave us the rules. Here you see where each one lives in the code, what goes in and what comes out.

## Two steps that work differently

`verify` and `merge` belong together, but there's one big difference. `verify` looks at **one page at a time**. `merge` needs **all pages at once**, because it compares them.

```mermaid
flowchart TD
    e1["Extraction<br/>of page 1"]:::input --> v1["<b>verify</b>"]:::work
    e2["Extraction<br/>of page 2"]:::input --> v2["<b>verify</b>"]:::work
    v1 --> p1["VerifiedPage"]:::good
    v2 --> p2["VerifiedPage"]:::good
    p1 --> m["<b>merge</b>"]:::work
    p2 --> m
    m --> r["MergedFindings"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

That's also why they're two files. You can check a page as soon as it has been read. You can run `merge` again whenever a new page has been added, and it costs nothing.

## A different type for checked cards

`verify` takes an `Extraction` and gives back a `VerifiedPage`. They hold nearly the same things. Why not use one type for both?

Because then you could forget to check. If `merge` accepted an `Extraction`, someone could skip `verify`, and nothing would complain. The map would look fine, with invented quotes on it. Now `merge` asks for a `VerifiedPage`, and `verify` is the function in our program that makes them from what the model said. The name of the type tells you what has been done to the data.

This is principle 3 in `PLAN.md`, typed boundaries. Python itself doesn't stop you from passing the wrong thing, though. The type is a clear label, not a lock.

## Changes to the shapes from section 01

You decided that the map keeps the quotes. That changed two shapes in `schema.py`, which is now version 2:

| Shape | Before | Now |
|---|---|---|
| `Definition` | No place for the quote | A required box `excerpt` |
| `Person` | One text, `why_they_matter`, and a list of addresses | A list of `Claim`s, called `why_they_matter`. Each has a statement, an address and a quote |

For people, I used `Claim`, which we already had for links. In the old form, a person could have one reason and three addresses, and you couldn't tell which address belonged to what. Now each reason carries its own proof.

## The exact description

This is the short version, for when you're reading the code.

**`find_on_page(wanted, page_text)`** returns the page's own words, or `None`. It forgives capitals, spaces, footnote marks such as `[1]` and `[a]`, and the style of quote marks and dashes. Everything else must match, with no gaps.

**`verify(extraction, run_dir, *, reason)`** returns a `VerifiedPage`:

1. Read the clean text from the run folder.
2. Drop each item whose excerpt has fewer than 3 words or isn't on the page. In the others, put the page's own words in place of the excerpt.
3. Remove other names and speakers that aren't on the page. An other name may be there in the plural. Drop a person whose name isn't there.
4. Save it as `verified/<name of the clean file>.json`. Write one diary line, with the counts and everything that was rejected.

**`merge(pages, run_dir, *, reason)`** returns a `MergedFindings`:

1. Group the concept cards by name, and then by other names that only one group uses. Repeat until nothing changes.
2. Make one `Concept` from each group. Keep all definitions, the most trusted first. Leave `ring` and `contested` alone.
3. Join people by name, and keep every reason.
4. Point the links at the joined concepts. Leave out those that have an end without one clear concept, or two ends that are the same.
5. Save it as `merged.json`. Write one diary line, with the counts, the names that were joined, the names that were unclear, and the links that were left out.

Neither step uses the network or a model, and neither raises an error over bad cards. A page where nothing survives is a valid result: an empty one.

**The 56 tests:** 22 are about finding a quote or a name, 11 about the rest of `verify`, and 23 about `merge`. If you ever rebuild it, take that order.

```bash
.venv/bin/python -m pytest tests/test_verify.py tests/test_merge.py -q
```

## Choices, and what we gave up

| Choice | Whose | What we gave up |
|---|---|---|
| Keep the quotes on the final map | Yours | A schema that never changes |
| Join by name and stated other names only | Yours | Duplicates that share no name stay apart |
| Don't guess about "contested" | Yours | Real disagreements aren't marked yet |
| Every comma must match | Mine | Some honest quotes are lost. The diary shows which |
| At least three words in a quote | Mine | Very short quotes are lost |
| The most common name is the title | Mine | The most trusted source doesn't always decide the title |

If you disagree with one of mine, say so. Each is a small change.

## Where this leaves us

Here's what became of each problem in this lecture:

| The problem | How we deal with it | What's left |
|---|---|---|
| Honest quotes differ in small ways | Compare words, and forgive what can't change the meaning | Small slips, such as a changed comma, still cost a card |
| Quotes that are invented or cut in half | They aren't on the page as whole words, so they go | Nothing, for quotes |
| A real quote that proves nothing | At least three words | A longer quote that doesn't support the definition. A reader can see it |
| Invented names and speakers | They must be on the page | A real name in the wrong place |
| One idea on several cards | Join by name and stated other names | The same idea under unrelated names |
| Several definitions | Keep them all, each with its proof | We don't say whether they disagree |

**What the first real page showed.** On 2026-12-30, we tried Wikipedia's long page about smart grids. The model copied all 8 quotes letter for letter, so no card was lost. But the `rejected` list had two good other names in it: "ANN" and "neural network". The page only has "ANNs" and "Neural networks". So the rule was too strict, and now a regular plural counts too. That's why it's worth reading that list.

**Can you explain it?** If you'd like to check yourself, try answering these aloud:

- Why is `quote in page_text` too strict and too loose at the same time?
- Why do we put the page's words on the map, and not the model's?
- An invented other name looks harmless. What could it do?
- Three pages say "mother". When do they become one concept, and when not?
- `contested` is `False`. What does that tell you, and what doesn't it?

**What's next:** the walkthroughs of [verify](../../walkthroughs/15-verify/0-overview.md) and [merge](../../walkthroughs/16-merge/0-overview.md) show the code itself. Section 06 takes `merged.json`, turns it into a graph, and works out which concepts belong in the middle.
