# Part 5: Is it any good?

*Lecture 04 · [Overview](0-overview.md) · Previous: [Part 4](4-putting-it-together.md)*

**The question for this part:** how do we judge the results, and make them better?

## Green tests don't mean good results

Most code is either right or wrong. If `fetch` saves the wrong bytes, a test fails. Extraction is different. The code can be perfect, all 19 tests can be green, and the model can still miss the main idea of the page.

No test can tell you that, because there's no single right answer. Two careful people reading the same page would write slightly different cards. So we need another way to judge, and it starts with something very simple: **do one page yourself, and compare.**

You did half of this in the overview. Before you read on, look at your notes, or at the ones I listed there.

## Comparing by hand

Let's say you read our page and decide that a good result should have four things. The model returns four cards. Put them side by side:

| What you wanted | What the model gave | |
|---|---|---|
| Sourdough starter | Sourdough starter, right definition | Good |
| Wild yeast | Wild yeast, right definition | Good |
| Wild yeast is part of the starter | *(nothing)* | **Missed** |
| Ana Brook | Ana Brook | Good |
| *(not wanted)* | "The Riverton café" as a concept | **Shouldn't be there** |

There are two kinds of mistakes here, and they feel very different when you use the program.

**Something that shouldn't be there** is easy to notice. You read the card and frown.

**Something missing** is silent. Nothing on the screen tells you. You only found it because you had read the page yourself. That's why reading a page first, before you look at the result, is so valuable. If you look at the result first, it all seems reasonable, and you won't ask what's not there.

## Two numbers for the two mistakes

People who build such systems use a number for each kind:

**Precision** answers: *of the cards I got, how many are right?* Here, 3 out of 4, so 75%.

**Recall** answers: *of the things I wanted, how many did I get?* Here, 3 out of 4 as well, so 75%.

They happen to be the same here, but usually they pull against each other. Tell the model "leave it out if you're unsure", and you'll get fewer wrong cards, but also miss more. Tell it "include everything that might matter", and the opposite happens.

Which mistake is worse for us? A wrong item on the map makes you doubt everything else on it. A missed one will probably turn up on another page, because we read many. So we lean towards precision. That's why our instructions say "leave the item out".

In section 09 we'll measure this properly, on many pages, against an answer key. For now, one page and a pencil will do.

## Making it better, one step at a time

Say you've compared three pages, and the café problem keeps coming back: the model makes cards for places that are mentioned only in passing. That's a *pattern*, and a pattern can be fixed. One odd card isn't worth chasing.

You could add a line to the instructions:

```text
- Include an item only if it helps a newcomer understand the topic.
  Leave out examples and places that are mentioned in passing.
```

Then you run the same three pages again and compare. Three things make this work well:

1. **Change one thing at a time.** If you change three lines and it gets better, you don't know which one helped. One of them may even have made it worse.
2. **Use the same pages.** Otherwise you're comparing pages, not instructions.
3. **Look at what got worse, too.** A line that removes the café may also remove something you wanted.

Our program helps you here. When the instructions change, the request changes, so its fingerprint does too. The new answer is saved *next to* the old one. Nothing is lost, and you can lay them side by side.

**When do you stop?** When the mistakes that are left are ones you can live with. It will never be perfect. Section 05 throws out cards with invented quotes, and section 06 pushes down what only one page mentions. The later steps are there because this step isn't perfect.

## What it costs

Reading costs money each time. Let's work out one page, with pretend prices of 2 dollars per million tokens in and 10 dollars out:

| | Tokens | Cost |
|---|---|---|
| The model reads a long page | 20,000 | 4 cents |
| The model writes its cards | 3,000 | 3 cents |
| One page | | 7 cents |
| A run of 40 pages | | 2.80 dollars |

So a single page is cheap, and a whole run isn't nothing. That's a good reason to try your instructions on two or three pages until you're happy, and only then do forty.

It also shows why saved answers matter so much. If only your *own* code changes, running it again costs nothing, because the questions are the same.

One limit to know about: we send each page whole. With a very long page, a model may skip over things in the middle. If your comparison shows that, we can cut long pages into pieces. That's already in `PLAN.md` for later.

## Your first real page

You need an API key for this, so it can wait. When you're ready, [the first-page walkthrough](../../walkthroughs/18-first-page/0-overview.md) has the commands. In short:

1. Pick one page you find interesting. Read it, and write down what you'd want from it.
2. Choose a model, look up its current price, and set a small `max_usd`.
3. Run `extract` on that page.
4. Compare the result with your notes, as in the table above.
5. For each card, look at the quote. Does it really say what the definition says? That's how you find the "card C" mistakes from part 2.

This is also the first time that the real API sees our form. I compared the form with Anthropic's rules, but it has never been sent. If something doesn't fit, you'll get an error straight away, and it'll be easy to fix.

## The end of the lecture

We started with a page full of sentences and the idea to "just ask the model". Here's what became of each problem we found:

| The problem | How we deal with it | What's left |
|---|---|---|
| A chat message is no use to a program | We send a form, and check it when it comes back | Almost nothing |
| The model makes things up | It must copy the sentence, and code looks for it | A real sentence that doesn't support the claim. You can spot that by comparing |
| A page tries to give orders | The page is kept in its own box, and the model can't do anything except fill in cards | Now and then a false card, which shows where it came from |
| Things go wrong along the way | It stops with a clear message, and saves nothing half-finished | You run it again |
| We don't know if it's any good | You compare by hand, change one thing, and compare again | It's never perfect, so later steps clean up |

If you look down the last column, you'll see that no problem is *completely* gone. That's normal when a model is involved. The skill isn't in making it perfect. It's in knowing exactly what can still go wrong, and having something in place that catches it.

**Can you explain it?** If you'd like to check yourself, try answering these aloud:

- Why do we send a form, when we could just ask for JSON?
- How can a card with a perfect quote still be wrong?
- A hidden line in a page fools the model. What's the worst that can happen, and why?
- Why does our code fill in the address, and not the model?
- All tests are green. What do you still not know?

**What's next:** read [the tests walkthrough](../../walkthroughs/14-extract-tests/0-overview.md), or go straight to building. Section 05 picks up where this ends: it takes these candidates and checks every quote.
