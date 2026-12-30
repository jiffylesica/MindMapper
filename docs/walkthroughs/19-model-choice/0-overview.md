# Walkthrough 19: choosing a model

*Before this: [Walkthrough 18, the first real page](../18-first-page/0-overview.md) · After this: [Lecture 06, From a list to a map](../../lectures/06-graph-and-rings/0-overview.md) · [Reading guide](../../README.md)*

This explains how we choose which model does which job, and how to compare models on the same page. It was added after the first real page, because 21 cents for one page is too much.

## Why it matters

One day, MindMapper should be a web page that others can use. Then you pay for every map that anyone makes. A map may need up to 40 pages, so the price of one page is multiplied by 40, and then by the number of maps.

Two rules follow from that:

- **Develop with the model that you'll deploy.** Our instructions are tuned by looking at results. If we tuned them for one model and used another, we'd have to start again.
- **Use the cheapest model that does the job well, for each job.** Reading pages happens 40 times for each map. Deciding what to read next happens less often, and may deserve a stronger model.

For the first rule, we gave up on a model that runs on your own Mac. We tried a small one on 2026-12-30. It was free, but a web page can't depend on your computer. It also missed everything about AI on the Smart grid page: all its quotes came from the first 3% of the text.

## Where the choice is made

```toml
# Which model does which job. Each name must be one of the models below.
[tasks]
extract = "claude-sonnet-5-6"
```

There's one job so far. When section 08 needs a model to make choices, it gets its own line here. The models themselves, with their prices, stand below it in the same file. That's explained in [the settings walkthrough](../18-first-page/1-the-settings.md).

`--model` in the command `one_page` picks another one for a single try, without changing the settings.

## Comparing fairly

`verify` is plain code, so it treats every model alike. But it can only count invented quotes. The local model showed why that isn't enough: nearly all its quotes were real, and still the result was useless. So look at three things, in this order:

1. **What's missing?** Compare with your own notes. This is where cheap models tend to lose.
2. **Do the meanings explain anything?** "One of three technology categories" doesn't.
3. **What was thrown out?**

Try to judge without knowing which model wrote what. We all see what we expect to see.

Each model keeps its own result in `runs/one-page/by_model/`, so nothing is overwritten.

## One trap with prices

Some models have two prices. Haiku 5.5 costs five times as much for questions of more than 100,000 tokens. Our cost formula knows only one price for each model. So a very long page would cost more than we think, and the spending limit would be wrong.

That's what `max_input_tokens` is for. If a page is longer, we don't send it to that model. It's a simple rule, and it keeps the sums right. Smart grid, which is very long, needs about 33,000.

## What we chose

On 2026-12-30, Opus, Sonnet and Haiku read the Smart grid page, and we compared the results without their names. No model invented a quote.

| Model | Concepts | Cost | What stood out |
|---|---|---|---|
| Opus 5.6 | 7 | 21 cents with the footnotes, about 15 without | Precise, but it found the least |
| **Sonnet 5.6** | 11 | 8 cents | The clearest explanations, and nearly everything that Opus found |
| Haiku 5.5 | 15 | 0.4 cents | Too broad, and several entries that explain nothing |

You chose Sonnet. Haiku costs a twentieth of it, so if maps get too expensive for a public web page, clearer instructions for Haiku are the first thing to try.

## What we don't know yet

- Our instructions follow Anthropic's advice, so a comparison with other companies' models would have to allow for that. We haven't compared any yet.
- One page isn't enough to choose. The answer key in section 09 will tell us more.
