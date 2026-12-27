# Part 4: The diary and the bill

*Walkthrough 04 · [Overview](../04-extract-tests.md) · Previous: [Part 3](3-a-good-answer.md) · Next: [Part 5, When it goes wrong](5-when-it-goes-wrong.md)*

Imagine you open a run from last week and wonder: which page gave us this concept, what did that cost, and did we really pay for it twice? These three tests make sure that the diary can answer.

Most of this work is already done by `call_llm`. If you ask the model through it, two of these tests nearly pass by themselves. They pass at the same stage as part 3.

## 9. Two lines: the question and the result

```python
def test_diary_shows_the_call_and_what_was_found(tmp_path):
    ask(tmp_path, FakeSend())
    call, found = events(tmp_path)
    assert (call["step"], found["step"]) == ("extract", "extract")
    assert call["reason"] == found["reason"] == "learn about bread"
    assert found["inputs"]["clean_file"] == "clean/sourdough.txt"
    assert found["outputs"]["concepts"] == 1
    assert found["outputs"]["people"] == 1
    assert found["outputs"]["links"] == 1
```

`call, found = events(tmp_path)` takes two lines out of the diary. If there are more or fewer, it fails right there.

`call_llm` writes the first line. It knows about the model and the cost, but it has no idea that this was about sourdough.

You write the second. It says *why* you read the page (`reason`), *which* text you read (`clean_file`), and *what came of it*: three counts. The counts are more useful than they look. If you scroll through the diary of a run and see "0 concepts" five times in a row, you know something is off, without opening a single file.

**If it fails:** `not enough values to unpack (expected 2, got 1)` means that your own line is missing.

## 10. The cost is counted once

```python
def test_cost_is_reported_once(tmp_path):
    result = ask(tmp_path, FakeSend())
    assert result.cost_usd == pytest.approx(0.007)
    assert sum(event["cost_usd"] for event in events(tmp_path)) == pytest.approx(0.007)
```

The stand-in always claims 1000 tokens in and 500 out. With the test's pretend prices, that's 0.007 dollars. The result has to say so.

The second check is the interesting one. It adds up the cost of *all* the lines in the diary. That's how you'd work out the price of a whole run. If both lines mentioned the cost, the sum would be double, and you'd think you had spent twice as much as you did.

**If it fails with `assert 0.014 == 0.007`:** that has happened. Leave the cost out of your own line. It's then zero.

## 11. The same page again is free

```python
def test_same_page_again_is_free(tmp_path):
    send = FakeSend()
    first = ask(tmp_path, send)
    again = ask(tmp_path, send)
    assert len(send.requests) == 1
    assert again.cost_usd == 0.0
    assert again.findings == first.findings
```

We ask about the same page twice. The stand-in must have been asked only *once*. The second time, `call_llm` finds the saved answer. It costs nothing, and gives the same cards.

This is the test that quietly protects your wallet. While you're working on later sections, you'll run the same pages many times.

**If it fails with `assert 2 == 1`:** the model was asked twice. There are two likely reasons. Either you called `send` yourself, and went around `call_llm`. Or something in your request is different each time, such as the current time. Then `call_llm` thinks it's a new question.

## Where this leaves us

Every page leaves two lines in the diary, the total adds up, and nothing is paid for twice. Now for the unhappy cases.

**Next:** [Part 5, When it goes wrong](5-when-it-goes-wrong.md)
