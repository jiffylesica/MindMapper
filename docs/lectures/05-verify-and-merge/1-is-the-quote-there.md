# Part 1: Is the quote on the page?

*Lecture 05 · [Overview](../05-verify-and-merge.md) · Next: [Part 2, What else needs proof?](2-what-else-needs-proof.md)*

**The question for this part:** when are two sentences "the same", if they aren't letter for letter?

## The simple way, and where it fails

In section 04 we checked quotes with one word, `in`. It asks whether one text appears inside another, letter for letter. Let's try it on the baking page, with four quotes:

```python
page_text = (
    "Bakers use a sourdough starter, a mix of flour and water[1] that has been left to ferment. "
    "Sourdough bread is made without packaged yeast."
)

quotes = [
    "a mix of flour and water[1] that has been left to ferment",
    "a mix of flour and water that has been left to ferment",
    "It takes about seven days to make a starter.",
    "Sourdough bread is made with",
]
for quote in quotes:
    print(quote in page_text, "|", quote)
```
```text
True | a mix of flour and water[1] that has been left to ferment
False | a mix of flour and water that has been left to ferment
False | It takes about seven days to make a starter.
True | Sourdough bread is made with
```

Two of these answers are what we want: the first and the third. The other two are wrong, and in opposite directions.

**The second quote is honest, and gets thrown out.** The model copied the sentence but left out `[1]`. That's a footnote mark. Wikipedia is full of them, and they stay in the text when we clean a page. A person would leave them out too.

**The fourth quote is false, and gets in.** Read it again: "Sourdough bread is made with". The page says "with*out*". But the letters w-i-t-h are there, at the start of "without", and `in` only looks at letters. It doesn't know what a word is.

So `in` is too strict and too loose at the same time. Making it stricter would throw out more honest quotes. Making it looser would let in more false ones. We need to compare something other than letters.

## Compare words, not letters

Think about how you'd check a quote by hand. You wouldn't go letter by letter. You'd find the first word, then see if the next word follows, and the next. You'd skip the footnote mark, because it isn't part of the sentence.

We do the same. First we cut both texts into **pieces**: words, and signs such as commas. Cutting a text into pieces like this is called **tokenizing**, and the pieces are called **tokens**. Then we look for the quote's pieces in the page's pieces, in the same order, with nothing in between.

This is what the pieces look like in our program:

```python
from MindMap.pipeline.verify import split_into_pieces

for text in ["Flour and  water[1], mixed.", "made without yeast", "made with"]:
    print([piece for piece, start, end in split_into_pieces(text)])
```
```text
['flour', 'and', 'water', ',', 'mixed', '.']
['made', 'without', 'yeast']
['made', 'with']
```

Look at the first line. The capital F is gone, the double space made no difference, and `[1]` isn't there at all. The comma and the full stop are still there, each as a piece of its own.

Now look at the other two. `with` and `without` are different pieces. So "made with" is no longer hidden inside "made without". The false quote is caught, without a special rule for it.

## What we forgive

Choosing how to cut is really choosing which differences don't matter. This is called **normalizing**: bringing two texts into the same form before you compare them. Here's what we forgive, and why each one is safe:

| Difference | Example | Why it's safe to forgive |
|---|---|---|
| Capitals | "The wild yeast" / "the wild yeast" | A quote may start in the middle of a sentence |
| Spaces and line breaks | "the dough⏎rise" / "the dough rise" | They're about layout, not meaning |
| Footnote marks | "water[1]" / "water" | They point to a source; they aren't part of the sentence |
| Style of quote marks and dashes | “bakery” / "bakery" | A model often types the simple ones |

There's one test for all of these: **could this difference change what the sentence says?** If not, we forgive it.

## What we don't forgive

Everything else must match: each word, each comma, each number. That's strict on purpose. Look at what a small change can do:

```python
from MindMap.pipeline.verify import find_on_page

page_text = (
    "Bakers can't hurry a starter. The dough grew by 3.5 cm. "
    "The yeast in the starter makes the dough rise.[citation needed]"
)

quotes = [
    "Bakers can",
    "The dough grew by 3",
    "The yeast makes the dough rise.",
    "The yeast ... makes the dough rise.",
    "Bakers can't hurry a starter.",
]
for quote in quotes:
    print(find_on_page(quote, page_text) is not None, "|", quote)
```
```text
False | Bakers can
False | The dough grew by 3
False | The yeast makes the dough rise.
False | The yeast ... makes the dough rise.
True | Bakers can't hurry a starter.
```

**"Bakers can"** says the opposite of the page. We keep a word such as "can't" in one piece, so half of it doesn't count.

**"grew by 3"** is a different number. A number such as 3.5 stays in one piece too.

**The third and fourth quotes leave something out.** Here it's harmless. But if you allow a gap, you could take the beginning of one sentence and the end of another, and build a quote that nobody ever wrote. So we allow no gaps.

The page also says `[citation needed]`. That isn't a footnote mark. It's a warning by Wikipedia's editors that nobody has proved this sentence. We don't skip it. If a quote runs right across such a warning and leaves it out, the quote fails. Your map should never hide a warning.

## Keep the page's words, not the model's

There's one last question. The model wrote "flour and water that", and the page says "flour and water[1] that". Both count as the same. Which one should we show on the map?

The page's. We promised that every excerpt really appears on the page, and that promise should be literally true. So `find_on_page` doesn't answer yes or no. It gives back the piece of the page that it found:

```python
from MindMap.pipeline.verify import find_on_page

page_text = "Bakers use a starter, a mix of flour and water[1] that has been left to ferment."
found = find_on_page("A mix of flour and water that has been", page_text)
print(found)
print(found in page_text)
```
```text
a mix of flour and water[1] that has been
True
```

The simple check with `in` works again, and this time it's always right. Anyone can repeat it, now or in a year, without our program. That's worth more than a slightly prettier quote.

## Where this leaves us

A quote passes if its words and signs are on the page, in the same order, with nothing missing. Differences that can't change the meaning are forgiven. What goes on the map is the page's own text.

**What this costs us.** Some honest quotes will still be thrown out. For example, a model may cut a sentence short and put a full stop where the page has a comma. We chose that side on purpose: a missing card is a smaller problem than a false one, and each rejected quote is written in the diary. If the first real pages show that many good cards are lost to one small habit, we'll see it there and can add a rule for it.

**What is *not* solved.** A quote can be on the page, word for word, and still prove nothing. And the quote isn't the only thing on a card that a model can make up.

**Next:** [Part 2, What else needs proof?](2-what-else-needs-proof.md)
