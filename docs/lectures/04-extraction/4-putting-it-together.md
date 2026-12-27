# Part 4: Putting it together

*Lecture 04 · [Overview](../04-extraction.md) · Previous: [Part 3](3-when-the-page-gives-orders.md) · Next: [Part 5, Is it any good?](5-is-it-any-good.md)*

**The question for this part:** what exactly will we build?

Parts 1 to 3 gave us the pieces: a form, instructions, and a safe way to hand over a page. Now we follow one page through the code, from beginning to end. By the end, you'll know what each function takes in, what it gives back, and what it does when something goes wrong.

## The journey of one page

```mermaid
flowchart TD
    page["A clean page,<br/>with its source"]:::input --> s1["<b>Stop 1</b><br/>Write the request"]:::work
    s1 --> s2["<b>Stop 2</b><br/>Ask the model,<br/>through call_llm"]:::work
    s2 --> s3["<b>Stop 3</b><br/>Does the answer<br/>fit the form?"]:::work
    s3 --> s4["<b>Stop 4</b><br/>Add the source, save,<br/>write in the diary"]:::work
    s4 --> done["An Extraction"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Stop 1 is a function of its own, `build_request`. The function `extract` does all four, and uses `build_request` for the first.

## Stop 1: write the request

We begin with a `CleanPage`. That's what `read` gave us in section 03. It holds the text, and a `Source` with the title, address and trust tier.

From this, we make the request. In section 02 you saw that a request is just a dictionary. This one brings together everything from the first three parts:

| Part of the request | What goes in it | Comes from |
|---|---|---|
| `model` | Which model to ask | Passed in |
| `max_tokens` | The longest answer we'll pay for | Passed in |
| `system` | Our instructions | Parts 2 and 3 |
| `messages` | One message, holding the page in its labelled box | Part 3 |
| `output_config` | The empty form | Part 1 |

The labelled box has three things in it: the title of the page, its text, and the topic. The topic comes last, because Anthropic found that models do better when a long text comes first and the question at the end. Why the title? Because "it" and "this method" are easier to understand if you know what the page is about.

There's one small thing to watch when we make the box. JSON likes to turn special letters into codes:

```python
import json

print(json.dumps({"page_text": "A café in Riverton"}))
print(json.dumps({"page_text": "A café in Riverton"}, ensure_ascii=False))
```
```text
{"page_text": "A caf\u00e9 in Riverton"}
{"page_text": "A café in Riverton"}
```

Both are correct JSON. But remember that the model must copy sentences letter by letter. If it reads `caf\u00e9`, it might copy that. So we use `ensure_ascii=False`, and the model sees what a person would see.

**Why is this a function of its own?** So that you can look at a request without sending it. `build_request` contacts nobody and costs nothing. When you wonder "what does the model really get to see?", you can call it and print the answer. That's the "no black boxes" promise again.

## Stop 2: ask, through the front door

Now we send it. The Anthropic library has a shortcut that does stops 2 and 3 in one line. We don't use it, and the reason goes back to section 02: **every question to a model goes through `call_llm`.**

`call_llm` doesn't know anything about extraction. But by using it, we get four things without writing them again:

- The question and the answer are saved.
- The same question is never paid for twice.
- Nothing is sent when the budget is used up.
- An answer that was cut off halfway is refused.

That last one deserves a moment. Suppose the model finds twenty concepts, but `max_tokens` runs out after twelve. The answer you have looks fine as far as it goes. You'd never know that eight are missing. `call_llm` looks at the stop reason, sees that it isn't `end_turn`, and raises an error. `extract` doesn't need to do anything about this. It just mustn't hide the error.

**How long should an answer be allowed to be?** Longer than you'd think. Many models think before they answer, and that thinking counts too. Anthropic's advice is to leave room for about twice the answer you expect.

## Stop 3: does it fit the form?

`call_llm` hands us the answer as text. Now our own check from part 1 does its work: `PageFindings` reads the text, and we get real cards, or an error.

If it doesn't fit, what should we do? We could try to repair it: skip the broken card and keep the rest. That's tempting, but then we'd be using an answer that we know went wrong somewhere, and nobody would notice. So we refuse the whole answer. We write in the diary that it didn't fit, and raise a `RuntimeError`.

This will be rare, because the service already holds the model to the form. But "rare" isn't "never", and you'll be glad of a clear message when it happens.

**What if the lists are empty?** Then all is well. A page about parking rules has nothing to say about sourdough, and three empty lists are the right answer. That isn't an error.

## Stop 4: add what we know, and keep it

The model has done its part. Now our code adds what it already knew: the source, the name of the file the text came from, and what the call cost. All of this goes into one object, an `Extraction`:

```python
class Extraction(StrictModel):
    """The findings of one page, stamped with the source by our code, not by the model."""

    source: Source
    clean_file: str
    findings: PageFindings
    cost_usd: float
```

We save it in `extracted/`, under the same name as the text file. So for one page you now have a whole family of files with one name: the page as it arrived, the clean text, and what was found in it.

Then we write in the diary what we found: how many concepts, people and links.

**So there are two diary lines for each page.** `call_llm` writes the first: "asked the model, and it cost this much". We write the second: "found this much". The cost goes only in the first one. If both had it, adding up the diary would give you double the real amount.

## When something goes wrong

Here's the same journey, with its three possible bad endings:

| What happens | Who notices | What you see | In the diary |
|---|---|---|---|
| The budget is used up | `call_llm`, before asking | `RuntimeError` | One line: refused |
| The answer was cut off | `call_llm`, after asking | `RuntimeError` | One line, with the cost, because it *was* paid for |
| The answer doesn't fit the form | `extract` | `RuntimeError` | Two lines: the call, then the refusal |

In all three, nothing is saved in `extracted/`. So if there's a file there, you can rely on it having passed.

One thing may surprise you. If you run a failed page again, you get the *same* failure, for free. The answer is saved, so `call_llm` replays it. To get a new answer, something in the request has to change. For a cut-off answer, that's a larger `max_tokens`.

## The exact description

This is the short version, for when you're building or reading the code.

**`build_request(page, *, topic, model, max_tokens)`** returns a dictionary:

- `model` and `max_tokens`, as given
- `system`: `SYSTEM_PROMPT`
- `messages`: a list with one message. Its `role` is `"user"`. Its `content` is JSON text with `page_title`, `page_text` and `topic`, made with `ensure_ascii=False`
- `output_config`: `{"format": {"type": "json_schema", "schema": PageFindings.model_json_schema()}}`

**`extract(page, run_dir, *, topic, send, ...)`** returns an `Extraction`:

1. Build the request.
2. Call `call_llm` with `step="extract"`, and pass on `send`, the prices and the budget.
3. Turn the answer into a `PageFindings`. If that fails, trace it and raise a `RuntimeError`.
4. Make the `Extraction`, save it as `extracted/<name of the clean file>.json`, and trace it. The diary line has `clean_file` and `topic` as inputs, and the numbers of `concepts`, `people` and `links` as outputs.

**`SYSTEM_PROMPT`** is the text we finished in part 3, with a few additions, such as what counts as a concept. It's in the file now, and [the code walkthrough](../../walkthroughs/04-extract/1-the-instructions.md) explains it line by line. As you read it, ask yourself: do I agree, and do I know why it's there? It's one of the few places in this project where wording matters more than code.

**The order to build it in,** and how many tests should fail after each step:

| Step | What you add | Failed | Passed |
|---|---|---|---|
| Start | Nothing | 18 | 1 |
| A | `SYSTEM_PROMPT` and `build_request` | 14 | 5 |
| B | `extract`, when all goes well | 5 | 14 |
| C | `extract`, when the answer doesn't fit | 0 | 19 |

```bash
.venv/bin/python -m pytest tests/test_extract.py -q
```

All three steps are done now, so all 19 pass. The numbers show which part of the code each group of tests depends on.

## Two choices we made, and what we gave up

**One question for everything, not three.** We ask for concepts, people and links at once. Asking three times might find more, but then we'd send and pay for the page three times. We'll start with one. If part 5 shows that links are often missed, for example, we can split them off.

**A short definition next to the quote, not only the quote.** The safest thing would be to use the quote itself as the definition, because then nothing could be twisted. But quotes are often unreadable on their own: "It makes the dough rise." What does? So we let the model write one plain sentence, and keep the quote beside it. The price is card C from part 2: a definition that says a bit more than its quote. We think that's worth it, because you can always compare the two.

## Where this leaves us

One page goes in. The model reads it, held to our form. Our code checks the shape, adds the source, saves everything and writes down what happened. If anything goes wrong, it stops with a clear message, and nothing half-finished is left behind.

But the tests for all this use a *pretend* model, which always gives the answer we prepared. They show that our code does its job. They can't show whether a real model finds the right things. That's what part 5 is about.

**Next:** [Part 5, Is it any good?](5-is-it-any-good.md)
