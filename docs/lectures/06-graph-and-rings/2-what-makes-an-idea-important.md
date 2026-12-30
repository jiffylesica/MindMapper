# Part 2: What makes an idea important?

*Lecture 06 · [Overview](0-overview.md) · Previous: [Part 1](1-from-a-list-to-a-network.md) · Next: [Part 3, From scores to rings](3-from-scores-to-rings.md)*

**The question for this part:** how do you turn "important" into a number?

## You can't measure it, so you look for signs

Important to whom? For what? There's no instrument for importance, as there is for weight. A baker, a chemist and a shopkeeper would each give you a different answer.

When something can't be measured directly, you look for something that you *can* count, and that usually goes along with it. That's called a **proxy**. A full restaurant is a proxy for good food. It's a useful sign, and sometimes it's wrong: perhaps it's just next to the station.

We have two such signs.

## Sign 1: many pages explain it

If eight out of ten pages about bread explain yeast, it's hard to understand bread without it. Different authors decided, each for themselves, that you need to know this.

It's a strong sign because the pages don't know about each other. One author can have a strange opinion. Eight are unlikely to have the same one.

We count *pages*, not definitions. If one long page explains yeast three times, that's still one author.

## Sign 2: many ideas are connected to it

Gluten is only on five pages. But kneading, dough and crumb are all explained with its help. Take it away, and the others hang in the air.

In a graph, this is easy to count: how many different dots is this one joined to? Measures like this one are called **centrality**, because they try to find out what's central. Ours is the simplest there is. There are cleverer ones. PageRank, which was made for ranking web pages, also asks how important the *neighbours* are.

We count *neighbours*, not lines. If yeast and dough are joined by three lines, dough is still one neighbour.

**This sign can mislead.** Links aren't found evenly. On our first real page, the models found between one and six links. A page that happens to state many connections makes its own ideas look central, although it's only one page. That's why you decided that pages count for 70% and links for only 30%.

## Making two counts comparable

We can't just add them. Ten pages and four neighbours are different things, and pages would nearly always win, simply because the numbers are bigger.

So we first turn each count into a share of the highest one. Dough is on 10 pages, and no idea is on more. So 10 is the full score, and yeast's 8 is 0.8. In the same way, 4 neighbours is the full score, and yeast's 1 is 0.25. Bringing different scales to one, from 0 to 1, is called **normalising**. Then we mix the two:

```python
pages = {"dough": 10, "yeast": 8, "gluten": 5, "kneading": 4, "crumb": 2, "scoring blade": 1}
neighbours = {"dough": 4, "yeast": 1, "gluten": 3, "kneading": 2, "crumb": 2, "scoring blade": 0}

for name in pages:
    from_pages = 0.7 * pages[name] / 10
    from_neighbours = 0.3 * neighbours[name] / 4
    print(f"{name:14} {from_pages:.3f} + {from_neighbours:.3f} = {from_pages + from_neighbours:.3f}")
```
```text
dough          0.700 + 0.300 = 1.000
yeast          0.560 + 0.075 = 0.635
gluten         0.350 + 0.225 = 0.575
kneading       0.280 + 0.150 = 0.430
crumb          0.140 + 0.150 = 0.290
scoring blade  0.070 + 0.000 = 0.070
```

That settles the question from the overview. Yeast comes just before gluten. With half and half, it would be the other way round: 0.525 for yeast, and 0.625 for gluten. Neither is "right". It depends on which sign you trust more, and that was your decision.

## What this number doesn't tell you

It's easy to forget where a number comes from once it stands there with three decimals. So let's be clear about its limits.

**It's relative.** 0.635 doesn't mean "63.5% important". It means: compared with the top idea *in this run*. You can't compare it with a score from another map.

**With few pages, it means little.** I tried it on our one real page about smart grids. All eleven ideas are on that one page, so each has the full score for pages, and all of them got at least 0.7. The number looks precise, and it knows nothing. It starts to be useful when several pages can agree or disagree.

**One giant can press down the rest.** Suppose that every page explains the topic itself, such as "bread", and the next idea is on only a third of them. Then even that second idea can hardly get past a middling score.

**It doesn't look at who says it.** A page from a university counts as much as a blog. The trust tier only decides which definition comes first.

You said that you'd like to explore this question further. It's in `PLAN.md`, with some ideas. The honest way to do it needs something to compare with: the answer key in section 09. Without it, we could invent a cleverer formula, but we wouldn't know whether it's better.

## Where this leaves us

Every idea has a score from 0 to 1. It comes from two counts that you can check by hand, and a weight that you chose. It's a sign of importance, not a measurement of it.

**What is *not* solved.** A score isn't a place. Is 0.575 in the middle, or not?

**Next:** [Part 3, From scores to rings](3-from-scores-to-rings.md)
