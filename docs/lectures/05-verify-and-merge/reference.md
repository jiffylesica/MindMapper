# Reference for lecture 05

*[Overview](../05-verify-and-merge.md)*

Only for looking things up. Everything here is explained in the parts.

## Words

| Word | Meaning | Explained in |
|---|---|---|
| Tokenizing, token | Cutting a text into pieces; one such piece | Part 1 |
| Normalizing | Bringing texts into the same form before comparing them | Part 1 |
| Entity resolution | Deciding which records are about the same real thing | Part 3 |
| Alias | An other name for the same thing | Part 3 |
| Embedding | A list of numbers that stands for the meaning of a text | Part 3 |
| Contested | Experts define it in ways that contradict each other | Part 4 |

## Where to find what

| I want to know... | Look in |
|---|---|
| What was thrown out from one page, and why | `verified/<page>.json`, under `rejected`, or the `verify` line in the diary |
| Which names were joined | The `merge` line in the diary, `joined_names` |
| Which names were too unclear to join | The same line, `unclear_names` |
| Which links were left out | The same line, `dropped_links` |
| The combined result | `merged.json` |

## Numbers and rules you can change

| What | Where |
|---|---|
| The smallest number of words in a quote (3) | `MIN_EXCERPT_WORDS` in `verify.py` |
| Which signs count as the same | `SAME_SIGNS` in `verify.py` |
| What counts as a footnote mark | The first line of `PIECE` in `verify.py` |
| Which differences between names don't matter | `name_key` in `merge.py` |

## Sources

This section uses only Python itself, no other library. I couldn't open these pages when I wrote the lecture (2026-12-27), so I checked what the code does by running it with Python 3.13. The addresses are for reading more:

- Python's `re` (patterns for finding pieces of text): https://docs.python.org/3/library/re.html
- `str.casefold` and `str.translate`: https://docs.python.org/3/library/stdtypes.html#str.casefold
