# Part 2: Make it show the sentence

*Lecture 04 · [Overview](../04-extraction.md) · Previous: [Part 1](1-ask-for-a-form.md) · Next: [Part 3, When the page gives orders](3-when-the-page-gives-orders.md)*

**The question for this part:** how do we notice when the model makes something up?

## Why would it make things up?

In the overview, the model said that a starter "takes about seven days to make". That isn't on our page. Why would it say so?

It helps to know a little about how a language model works. It writes one small piece of text at a time. For each piece, it picks something that fits well with everything that came before. Two things influence that choice: the text you gave it, and the patterns it learned from the enormous amount of text it was trained on.

The model doesn't keep those two apart. It has read thousands of articles about sourdough, and many of them mention a week. So when it writes about starters, "seven days" fits well. It isn't lying, and it isn't careless. From the inside, there's no difference between "this was on the page" and "this usually goes with sourdough".

When a model states something that isn't supported by what it was given, we call it a **hallucination**.

Two things make this difficult for us. First, **a made-up statement sounds exactly like a real one**. The tone is just as sure. Second, **it may even be true**. Many starters do take about a week. But our map promises that everything on it can be traced to a source. "True, but I can't tell you where it's from" breaks that promise.

## You can't fix it by asking

The first idea is to add a line to the instructions: "Use only what is on the page."

Do add it. It helps. Anthropic recommends it, and also recommends telling the model that it's fine to say "I don't know". But instructions make a mistake *less likely*. They don't tell you *which* answers are the mistakes. If 1 card in 20 is made up, you're left with 20 cards that all look fine.

So we need something else: a way to catch a bad card after it has been written.

## The trick: ask for the evidence

How do you deal with this between people? If a colleague says "the report says sales went down", you ask: "Where does it say that?" If they can point to the sentence, you both look at it. If they can't, you know enough.

We do the same. Every card has a box called `excerpt`, and the model must copy the sentence there, word for word. This is called **grounding**: every statement is tied to a piece of the text.

Copying is a small extra job for the model. For us it changes everything, because *a copied sentence can be checked by plain code*. Either those letters are on the page, in that order, or they aren't. We don't need a second model for that, and there's no judgement in it.

### Two boxes with two different jobs

Before we try it, look at the two boxes on a card that are easy to mix up:

- The **definition** is written by the model, *in its own words*. It's a short explanation for the reader. It is **not** supposed to appear on the page word for word.
- The **excerpt** is copied from the page. It's the evidence for the definition. It **must** appear on the page word for word.

Our code checks only the excerpt. It can't check the definition in the same way, because the definition is a rewording. "Wild yeast is what makes sourdough rise" isn't on the page, and that's fine. What we want to know is whether the sentence it's *based on* is there.

### Trying it

Here's our page, and three cards that might come back:

```python
page_text = (
    "Sourdough bread is made without packaged yeast. Instead, bakers use a sourdough starter, "
    "a mix of flour and water that has been left to ferment. "
    "The wild yeast in the starter makes the dough rise.\n"
    'Food writer Ana Brook calls the starter "the heart of the bakery". '
    "A café in Riverton has kept the same starter alive since 1950."
)

cards = {
    "A": {
        "definition": "Wild yeast is what makes sourdough rise.",
        "excerpt": "The wild yeast in the starter makes the dough rise.",
    },
    "B": {
        "definition": "A starter takes about seven days to make.",
        "excerpt": "It takes about seven days to make a starter.",
    },
    "C": {
        "definition": "Sourdough is healthier than other bread.",
        "excerpt": "Sourdough bread is made without packaged yeast.",
    },
}

for letter, card in cards.items():
    print(letter, card["excerpt"] in page_text)
```
```text
A True
B False
C True
```

The important part is `card["excerpt"] in page_text`. It asks: does this excerpt appear in the page, letter for letter? The definitions are in the cards, but this code never looks at them. So `True` means "the excerpt is on the page". It doesn't mean "the definition is right".

Let's go through the three cards.

**Card A is good.** The excerpt is on the page, so the code says `True`. That's all the code can tell us. If we then read the two boxes ourselves, we see that the definition says the same thing as the excerpt, in other words. So the card really is good, but that second step took a person.

**Card B is caught.** The model remembered "seven days" from its training. Asked for the sentence, it had to produce one, so it wrote a sentence that *would* have been on the page if the fact had been. It looks convincing. But it isn't there, and the check says so.

This is why the trick works so well. The model can invent a fact, and it can invent a quote, but it can't put that quote on the page.

## The one that gets through

**Card C is the difficult one.** Look at it again. The sentence is really on the page, copied perfectly. The check says `True`. But "made without packaged yeast" doesn't mean "healthier". The model jumped to a conclusion.

It's important to be clear about what the check proves:

| It proves | It doesn't prove |
|---|---|
| The excerpt is on the page | The definition says the same as the excerpt |

You might ask: why not make the model copy the definition too? Then everything could be checked. We could, but a sentence on its own is often hard to understand. "It makes the dough rise" is a perfect quote, but what is "it"? A definition in plain words is more useful to a reader, so we accept that this box can't be checked automatically. Part 4 comes back to this choice.

So is the quote useless for card C? No. It still does something valuable: it puts the claim and its evidence next to each other. If you read card C, you'll see within seconds that the sentence doesn't support it. Without the quote, you'd have to search the whole page to find out.

We can also make card C less likely. That's why the small print next to `definition` says "using only the excerpt". And it's why the quote is the *first* box on the card. The model writes from top to bottom. If the quote comes first, the evidence is already there when it writes the definition. The other way round, it would write a claim first, and then go looking for something to back it up.

## Who does what

Let's put each problem where it gets handled, so nothing is left hanging:

| The problem | What we do | Where |
|---|---|---|
| The model adds things from memory | The instructions say "only this page" | Here, in the instructions |
| It invents a sentence (card B) | Plain code looks for the quote and throws the card out | Section 05, `verify.py` |
| It stretches a real sentence (card C) | The quote comes first; a person compares the two | The form, and part 5 of this lecture |

Notice that `extract` itself doesn't check the quotes. It would be easy to add, so why wait? Because finding a quote is less simple than it looks. What if the model writes "Wild yeast" with a capital, or the page has a line break in the middle? Is that still the same sentence? Section 05 is about exactly those questions. Until then, everything `extract` returns is a candidate, not a fact.

## Something we should never ask

There's one box you may be missing on the form: the address of the page.

It's tempting to add it. But think about what would happen. The model would fill it in with something that *looks* like an address. If it gets one letter wrong, the one thing we use for checking would itself be made up.

And there's no need to ask, because we already know. *Our* code downloaded that page. So our code writes down the source, next to the model's findings. The same goes for the trust tier, which is your judgement, and for the cost.

That's a rule worth remembering for any program that uses a model: **don't ask it for anything you already know.**

## Where this leaves us

A model can't reliably tell us what it made up. So we don't rely on it. We ask for the sentence, and let plain code look for it. Made-up quotes are caught for certain. Stretched ones aren't caught automatically, but they're easy to see. And the source never passes through the model at all.

Our instructions have grown:

```text
You read one web page and fill in the form with what the page says about a topic.

- Use only the page. Leave out anything you know from elsewhere, even if it is true.
- For each item, first copy the sentence that supports it, exactly as it is written.
- If no sentence supports an item, leave the item out.
- If the page says nothing about the topic, return empty lists. That is a good answer.
```

The last line matters more than it seems. Without it, a model that finds nothing may feel that it has failed, and come up with something.

**What we have *not* solved.** So far, we've assumed that the page is honest. It's just text, and the model reads it. But who wrote that text? In part 3, somebody did it on purpose.

**Next:** [Part 3, When the page gives orders](3-when-the-page-gives-orders.md)
