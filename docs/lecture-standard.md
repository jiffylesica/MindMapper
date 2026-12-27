# Lecture standard

This is the quality bar for every file in `docs/lectures/`, `docs/walkthroughs/` and `docs/lectures/cc/`. It exists because a lecture that is short, vague, or has exercises you can't start has failed, however neat it looks. Before delivering a lecture, check it against the checklist at the bottom.

## The teaching style (the model to copy: `docs/pydantic-explained.md`)
Jiffy confirmed on 2026-12-21 that this guide is how teaching should work here. Before writing anything, reread its sections 1 to 5 and match them. In short: **break it down, build up gradually, show it.**

1. **Start with the whole idea in one minute.** One everyday picture, one flowchart, and a table matching each part of the picture to its technical name. Everything later adds detail to that picture.
2. **Show the problem before the tool.** Let the reader see what goes wrong without it.
3. **One running example that grows.** Start with the smallest version and add one thing at a time. Keep the same everyday picture throughout; don't switch analogies in every section. Choose a picture from the reader's own life whose parts match the code almost one to one (texting a paid tutor worked as the picture for a paid model call; a shop till was rejected as hard to relate to).
4. **One new idea per section.** If a section needs two new ideas, split it.
5. **Code, then its real output, then a line-by-line reading.** Show failures as well as successes.
6. **Use visuals wherever something flows, branches, nests or is compared.** Mermaid flowcharts for flows and structures; tables for comparisons and for the parts of a message. **No text-drawn box diagrams**: they were tried and were hard to read. Aim for 8 boxes or fewer per flowchart, with short labels. Never name a box with a word Mermaid reserves (`call`, `click`, `href`, `end`, `style`, `class`, `graph`, `subgraph`, `default`): `call` broke two charts in lecture 02.
7. **Keep colours consistent:** blue is data, purple is work being done, green is a good result, red is an error or a stop. Say so once near the top.
8. **Name the traps.** Where a reader is likely to be misled, say so directly and show the surprise.
9. **Say what it does *not* do.** Every tool or piece of code has limits; list them.
10. **Finish by putting it together:** one complete example, a cheat sheet, and a few quick optional questions with answers.

Sentences are short and conversational. A dense bullet that packs in several facts is a sign the idea needs its own paragraph, table or picture.

**Colour block to paste at the end of each flowchart:**
```
classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

## Principles
1. **Depth over brevity.** Length is fine; vagueness is not. If a reader could ask "but what does that actually mean?", answer it in the lecture.
2. **One idea, one place, four parts.** Every concept gets its own subsection with the same four labelled parts (below). Never merge plain English, technical term and example into one bullet.
3. **Build in order.** A concept may only use ideas already explained earlier in the lecture (or in a previous lecture, named). Put a short glossary at the end.
4. **Show real data.** Examples show the actual input and the actual output (a sentence, a table, a JSON snippet), not "text goes in, data comes out".
5. **Exercises are optional and teachable.** Jiffy learns mainly by reading, hand-written notes, follow-up questions and building, so exercises sit in one section marked optional and nothing else depends on them. When included, every exercise says which concept section it practises, gives exact steps, shows a finished example first, states what "done" looks like, and has an answer key or checkable result. A reader must be able to start within a minute.
6. **Answers are findable but not in the way.** Predict-first answers and exercise answer keys sit in a final "Answer key" section, so you can try before you look.
7. **Plain English first.** Everyday words and short sentences. A technical word is introduced only after the plain description, and defined once, with how it differs from near neighbours.
8. **Verified facts only.** Library, pricing, API or tool claims are checked against current official docs and cited; anything unchecked is labelled.

## The four parts of every concept subsection
- **In plain English:** 3 to 6 sentences with no jargon. Say what it is, what it is for, and what it is not.
- **The technical term:** the proper name, a precise definition, and how it differs from the nearest similar term.
- **Worked example:** a complete, concrete walk-through with real values, step by step. Everyday topics (a kitchen, a library, a bicycle), chosen to be the simplest for that idea.
- **In this project:** exactly where the idea shows up (file, stage, test), and what would go wrong without it.
Optional fifth part when useful: **Common confusion** (a wrong belief people have, and the correction).

## Process or pipeline steps
When a lecture explains a sequence (like the seven research steps), each step gets its own subsection with: what happens (plain English), the input (with a concrete example), the output (with the matching concrete example), which file or function does it, how it can go wrong, and which principle protects it.

## Exercise format (for the optional exercises section)
Each exercise has these labelled parts:
- **Practises:** which concept sections it uses.
- **Time and tools:** minutes, and what you need (browser, text file, Python).
- **Goal:** one sentence.
- **Worked example first:** a finished mini version on a different topic, so the target is visible.
- **Your task:** numbered, concrete steps; any data needed is provided in the lecture, not left for the reader to invent.
- **What "done" looks like:** a checkable description or a table to match.
- **Stuck?** Rung 1 and 2 of the hint ladder, specific to this exercise.
Order exercises from "copy the pattern" to "vary it" to "apply it on your own", and end with a task that connects to the MindMap.

## Required order of a lecture file
1 Where this fits · 2 What you'll be able to explain afterward · 3 The whole idea in one minute (picture, flowchart, matching table, and the problem it solves) · 4 Prerequisites and words to know · 5 Concepts (each with the four parts) · 6 How the pros do it / design options · 7 The spec (what you will build or understand, exactly) · 8 Predict first (optional) · 9 Optional exercises · 10 Apply to the MindMap · 11 Hint ladder · 12 Pitfalls · 13 Explain-back checklist · 14 Cheat sheet and glossary · 15 Further reading (links checked to resolve) · 16 Answer key.

## Walkthroughs
Walkthroughs keep the five parts listed in `CLAUDE.md`, taught in the style above:
- Part 1 is the whole idea in one minute, with a flowchart and a matching table.
- Before the block-by-block part, teach any Python syntax the code relies on, using tiny runnable examples.
- Group the blocks by the job they do, not just by file order, and introduce each group with the question it answers.
- Every block is still quoted exactly, and none is skipped.
- Tests are explained as promises, slowly (model: groups 2 to 7 of `docs/walkthroughs/02-llm-tests.md`). Short bullets were tried and were not enough.
  - Each group opens with what it is about, why its tests belong together, what could go wrong, and when they pass.
  - Each test gets its own heading and four parts: the story (everyday words), the code (exact), "slowly" (step by step with real values), and "if your code gets it wrong" (likely mistakes and the real message each one produces).

## Pre-delivery checklist
- [ ] It opens with the whole idea in one minute: everyday picture, flowchart, matching table.
- [ ] One running example grows through the document, one new idea per section.
- [ ] Flows, branches and structures are Mermaid flowcharts; there are no text-drawn diagrams.
- [ ] Traps and limits ("what it does not do") are stated.
- [ ] Every concept has the four labelled parts, each substantial.
- [ ] Every process step has input, output, file, failure and principle.
- [ ] Every example shows real values.
- [ ] (If exercises are included) every exercise has all seven labelled parts and a worked example.
- [ ] (If included) every exercise's data is in the lecture or a named fixture.
- [ ] Every predict-first question and optional exercise has an answer-key entry.
- [ ] Toy code snippets were actually run; library facts are cited.
- [ ] Exercises, if any, are marked optional and nothing later depends on them.
