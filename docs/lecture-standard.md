# Lecture and walkthrough standard

This is how lectures (`docs/lectures/`), walkthroughs (`docs/walkthroughs/`) and Claude Code lessons (`docs/lectures/cc/`) are written. **Reread it before writing one, and check the result against the list at the end.**

**Models to copy:** `docs/pydantic-explained.md` for building up an idea slowly, and [lecture 04](lectures/04-extraction/0-overview.md) with its folder for the structure.

Changed on 2026-12-27, after Jiffy found the first version of lecture 04 cryptic, arbitrary in its sections, too compressed, and overwhelming as one long file. Documents written before that date (lectures 00 to 03, walkthroughs 01 to 12) still have everything in one long `0-overview.md`. Divide one into parts when Jiffy asks.

## Who we write for

Jiffy is building something like this for the first time. They're a capable reader who knows some Python and git, but not web, AI or software-design terms. If a sentence only makes sense to someone who already knows the topic, it has failed.

## Structure: one folder for each document

**Every lecture and walkthrough is a folder, and its first file is always `0-overview.md`.** Nothing lies loose next to the folders. It has two layers:

```
docs/lectures/04-extraction/
    0-overview.md                         the main file: short, read first
    1-ask-for-a-form.md
    2-show-the-sentence.md
    ...
    reference.md                          words, code and links, only for looking up
```

**The main file** can be read in one short sitting. It says what the problem is, shows it on a concrete example, shows how the parts fit together (one flowchart and one table with links), and what we'll have at the end. It doesn't try to teach the details.

**Each part** answers **one question**, and can be read in one short sitting (roughly 1,000 to 1,800 words). It has:
1. A line with links to the overview, the previous part and the next.
2. The question it answers, in plain words.
3. The explanation, building up step by step.
4. **"Where this leaves us"**: a real conclusion. What was solved, how, what is *not* solved, and where that gets handled. This leads into the next part.

**Numbers show the reading order, and no number is used twice.**
- *Lectures* have the number of their section.
- *Walkthroughs* have one running number across all sections (01, 02, 03...). A new one gets the next free number. Within a section, the code comes before its tests.
- Under the title of each `0-overview.md` is a line with links: what to read before it, and what after it.
- `docs/README.md` is the reading guide. Add each new document there in the same turn.

Number the parts too, so that the order is clear. Give a part a name that says what it's about, not a category such as "Concepts".

## How to divide the material

**Divide by problem, not by topic.** Start with the simplest thing that could work. Show what goes wrong. Solve that. Show what still goes wrong. Each part exists because the one before left a problem. If you can swap two parts and nobody notices, the division is arbitrary.

**Finish what you start.** Never name a problem without following it to the end: what happens, what we do about it, where in the project that happens, and what is left. Follow one concrete case all the way through. If something is handled later, say in which section, and why it's safe to wait. A table with one line per defence isn't an explanation.

## How to explain

1. **Write in paragraphs.** Bullets and tables are for lists and comparisons, not for explanations. If a bullet needs a second sentence to be understood, it should be a paragraph.
2. **Say why before how.** Before showing a solution, make sure the reader feels the problem. Before showing code, say what it's going to do.
3. **One step at a time.** Don't introduce two new things in one sentence. After a new idea, stop and look at it: show it, say what to notice, then go on.
4. **Give the context.** When something from an earlier section comes back, remind the reader in half a sentence what it was.
5. **Use one realistic example all the way through,** as close to the real project as possible, and the same one in the lecture, the tests and the walkthrough. Everyday topics (bread, bicycles, plants). Never energy data.
6. **Don't force a metaphor.** First try having the reader do the task by hand; that often explains it better than any picture. Use a comparison where it makes one hard point clearer, and then let it go. If a metaphor needs its own explanation or a table of what stands for what, drop it. (Rejected so far: a shop till; a friend filling in cards for a trip.)
7. **Show code, then its real output, then talk about it.** Run every example. Each part must run on its own.
8. **Be honest.** Say what doesn't work, what was not tested, and what is a judgement. If an example is invented, such as a model's answer, say so.
9. **Technical terms** come after the plain explanation, once, in bold. Collect them in `reference.md`.
10. **Check the facts.** Anything about a library, an API, a price or a limit comes from current official documentation, with a link in `reference.md`.

**Pace over quantity.** It's better to explain four things so well that they stay than to mention twelve. Leave out what the reader doesn't need yet.

## Diagrams

Use a flowchart where something flows, branches or has an order. Use Mermaid, never text-drawn boxes. At most about 8 boxes, short labels, and always introduced or discussed in the text.

Colours: blue is data, purple is work, green is a good result, red is a problem.

```
classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Never name a box with a word that Mermaid reserves: `call`, `click`, `href`, `end`, `style`, `class`, `graph`, `subgraph`, `default`.

## What a lecture must contain, somewhere

- Where we are in the project, and why we need this now.
- The exact description of what will be built, as a short section in the part about building. A reader must be able to write the code from it.
- The choices we made, what we gave up, and which choices are Jiffy's.
- The order to build it in, with the number of tests that should fail after each step.
- What is still unsolved at the end.
- A few questions to check yourself (optional, no answers needed if the text gives them).

Exercises are optional. Leave them out unless they really help. Nothing may depend on them.

## Walkthroughs

A walkthrough explains code that exists. Its main file says what the code (or tests) is for, how the pieces fit, how to run it, and what a good result does *not* prove.

- Divide the parts by what the code does, not by its order in the file. A short file can stay in one document.
- Quote every block exactly, and leave none out. Update the walkthrough in the same turn as the code.
- For each block: what it's for, then a slow reading, then why it's done this way (with one alternative we rejected), and the traps.
- **Tests:** for each one, what could go wrong in real life, the code, a slow reading, and what you'd see if it fails (real messages, from deliberately broken code).

## Before handing it over

- [ ] The main file is short, and someone who reads only that knows what this is about.
- [ ] Each part answers one question and ends with a real conclusion.
- [ ] Each problem that's mentioned is followed to the end.
- [ ] The parts are in this order for a reason that you can say in one sentence.
- [ ] No explanation is squeezed into a bullet or a table cell.
- [ ] The same realistic example runs through the lecture, the tests and the walkthrough.
- [ ] Someone who doesn't know the topic would understand each paragraph.
- [ ] All code was run, all quotes are exact, all charts parse, and all links work.
