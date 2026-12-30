# Lecture 04: Extraction

*Before this: [Walkthrough 12, the section 03 tests](../../walkthroughs/12-web-tests/0-overview.md) · After this: [Walkthrough 13, the extraction code](../../walkthroughs/13-extract/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It tells you what extraction is, why it's harder than it looks, and how the five parts of this lecture fit together. Read this first. Then take the parts one at a time, with breaks. You don't have to do them in one sitting.

## Where we are

At the end of section 03, we can find a page, download it and clean it. What we have then is a text file. Here is a small one, from a baking website. We'll use this page through the whole lecture:

> Sourdough bread is made without packaged yeast. Instead, bakers use a sourdough starter, a mix of flour and water that has been left to ferment. The wild yeast in the starter makes the dough rise.
>
> Food writer Ana Brook calls the starter "the heart of the bakery". A café in Riverton has kept the same starter alive since 1950.

And here is what we want in the end: a map. A map needs separate things with names, and lines between them. A text file has neither. It only has sentences.

Somebody has to read the page and turn sentences into things. That job is called **extraction**.

## First, do it by hand

Suppose the topic is "how sourdough bread works", and *you* have to do the reading. Take a minute and think about what you'd write down before you go on.

You'd probably end up with notes like these:

- **Sourdough starter**: a mix of flour and water that has been left to ferment.
- **Wild yeast**: makes the dough rise. It's in the starter.
- **Ana Brook**: a food writer who talks about starters.

You'd probably leave out the café in Riverton. It's on the page, but it doesn't help anyone understand how sourdough works.

That took you a minute, and it felt like one simple action. But look at what you really did:

1. You wrote each note **in the same way**: a name, then what it is.
2. You wrote only **what the page says**. You may know other things about bread, but you kept them out.
3. You **knew who was speaking**. The page is something you read. It isn't someone giving you orders.
4. You could **check your notes** afterwards, by looking back at the page.
5. You had a feeling for whether you'd done it **well**.

You did all of that without thinking. A program that asks a language model to do the reading gets none of it for free. Each one has to be arranged.

## What happens if we just ask

Let's try the obvious thing. We send the page to a model with one line: *"What are the main concepts here?"* It might answer like this:

> Great question! This page is about sourdough, a delicious and healthy type of bread. The key idea is the starter, which takes about seven days to make. You might also want to look into BakeFast Instant Yeast!

(I wrote this answer myself, to show typical problems. No model was asked.)

It sounds helpful. But try to build a map from it:

- It's a chat message. Where does one concept stop and the next begin? A program can't tell.
- "Healthy" and "seven days" aren't on the page. The model added them.
- And where does BakeFast Instant Yeast come from? It isn't in the text you read above. Part 3 shows how something like that can get in.

So asking is easy. Getting an answer you can *use*, *trust* and *check* is the real work. Each part of this lecture takes one of these problems and solves it as far as it can be solved.

## The five parts

```mermaid
flowchart TD
    p0["Just ask the model"]:::input --> x1["Problem: it's only a chat message"]:::bad
    x1 --> p1["<b>Part 1</b><br/>Ask for a filled-in form"]:::work
    p1 --> x2["Problem: neat, but some of it<br/>is made up"]:::bad
    x2 --> p2["<b>Part 2</b><br/>Make it show the sentence"]:::work
    p2 --> x3["Problem: the page itself<br/>may try to give orders"]:::bad
    x3 --> p3["<b>Part 3</b><br/>Limit what a page can do"]:::work
    p3 --> p4["<b>Part 4</b><br/>Put it together in code"]:::good
    p4 --> p5["<b>Part 5</b><br/>Find out if it's any good"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

| Part | The question it answers |
|---|---|
| [1. Ask for a form](1-ask-for-a-form.md) | How do I get an answer that a program can use? |
| [2. Make it show the sentence](2-show-the-sentence.md) | How do I notice when the model makes something up? |
| [3. When the page gives orders](3-when-the-page-gives-orders.md) | What if a page tries to trick the model? |
| [4. Putting it together](4-putting-it-together.md) | What exactly will we build? |
| [5. Is it any good?](5-is-it-any-good.md) | How do I judge the results, and make them better? |

There's also a small [reference page](reference.md) with the new words and links. You don't need to read it. It's there to look things up.

Parts 1 to 3 build on each other, so take them in order. Along the way, we'll write one real thing: the **instructions for the model**. They begin with one line, and each part adds what it has taught us.

## What we end up with

When all of it is built, one page goes in, and this comes out:

```mermaid
flowchart LR
    page["Clean text<br/>and its source"]:::input --> extract["<b>extract</b>"]:::work
    extract --> c["Concepts"]:::good
    extract --> p["People"]:::good
    extract --> l["Links between<br/>concepts"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
```

Every item comes with the sentence it was taken from, and with the address of the page. They're still *candidates*, though. Section 05 checks the sentences, and only what passes gets onto the map.

## Practical things

- **What exists already:** everything in `src/MindMap/tools/extract.py`, written by Claude on 2026-12-27 at your request, and 19 tests that pass. There's [a walkthrough of the code](../../walkthroughs/13-extract/0-overview.md) and [one of the tests](../../walkthroughs/14-extract-tests/0-overview.md).
- **Cost:** nothing. We use a pretend model until you have an API key and decide to spend something.
- **What you should know first:** `call_llm` from section 02, and `CleanPage` and `Source` from section 03.
- **The examples:** all code was run, and the output is real. Each part can be run by itself. The model's answers are written by me, as examples. What I say about Claude's API comes from Anthropic's documentation, read on 2026-12-27.

**Next:** [Part 1, Ask for a form](1-ask-for-a-form.md)
