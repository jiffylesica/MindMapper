# Walkthrough 22: the tests for the graph and the ranking

*Before this: [Walkthrough 21, the code of the ranking](../21-rank/0-overview.md) · [Reading guide](../../README.md)*

This is the main file. It covers `tests/test_graph.py` and `tests/test_rank.py`.

## What are we testing?

Whether the *rules* are followed. The sum must be right, the limits must be where they should be, and nothing may disappear without a reason.

We're **not** testing whether the rules are good. No test can say if 0.6 is the right limit for the core. For that, we need real maps, and later the answer key in section 09.

Most of these tests use very simple numbers, so that you can check them in your head. That's deliberate. If you need a computer to know what a test should give, you can't tell whether the test itself is right.

## The parts

| Part | Tests |
|---|---|
| [1. The tests for the graph](1-graph-tests.md) | 8 |
| [2. The tests for the ranking](2-rank-tests.md) | 17 |

## Running them

```bash
.venv/bin/python -m pytest tests/test_graph.py tests/test_rank.py -q
```

All 25 pass. One more test, in `tests/test_config.py`, checks that the limits in the settings must be in order. The failure messages in the two parts are real. They come from versions that I broke on purpose.

**Next:** [Part 1, The tests for the graph](1-graph-tests.md)
