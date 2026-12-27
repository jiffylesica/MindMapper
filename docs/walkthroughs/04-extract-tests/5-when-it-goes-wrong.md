# Part 5: When it goes wrong

*Walkthrough 04 · [Overview](../04-extract-tests.md) · Previous: [Part 4](4-diary-and-bill.md)*

There are three ways for a page to end badly. In each case we want the same thing: a clear error, a line in the diary, and **nothing in `extracted/`**. That last one matters most. Later steps trust whatever they find in that folder.

```mermaid
flowchart TD
    a["Start"]:::input --> b{"Is there<br/>budget left?"}:::work
    b -->|"no: test 14"| stop["An error, a diary line,<br/>and no file"]:::bad
    b -->|yes| c{"Did the model<br/>finish?"}:::work
    c -->|"no: test 13"| stop
    c -->|yes| d{"Does the answer<br/>fit the form?"}:::work
    d -->|"no: test 12"| stop
    d -->|yes| ok["Save it"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

`call_llm` takes care of the first two questions. The third is the job of `extract` itself.

## 12. An answer that doesn't fit is refused

```python
@pytest.mark.parametrize(
    "answer",
    [
        "Sure! The main idea is the sourdough starter.",
        {"concepts": [CONCEPT]},
        {"concepts": [CONCEPT | {"excerpt": ""}], "people": [], "links": []},
        {"concepts": [CONCEPT | {"source_url": "https://x.example"}], "people": [], "links": []},
        {"concepts": [], "people": [], "links": [LINK | {"link_type": "is_near"}]},
    ],
    ids=["not JSON", "parts missing", "empty quote", "extra box", "unknown link type"],
)
def test_answer_that_does_not_fit_the_form_is_refused(tmp_path, answer):
    with pytest.raises(RuntimeError):
        ask(tmp_path, FakeSend(answer))
    assert not (tmp_path / "extracted").exists()
    assert len(events(tmp_path)) == 2  # the call, then the refusal
```

This test runs five times, each time with a different broken answer. The `ids` at the end give each run a name, so a failure tells you which one it was. Let's go through them:

- **not JSON.** The model chats, and there's no form at all.
- **parts missing.** There are concepts, but no lists for people and links.
- **empty quote.** A card without evidence. This is the one that could really slip past the API, because it doesn't apply the "at least one letter" rule.
- **extra box.** The model added a `source_url`. We didn't ask for one, and we don't want one that a model wrote.
- **unknown link type.** `is_near` isn't one of our four kinds of links.

The service should prevent most of these. We test them all the same, because our check is the last line of defence, and because you might use another model one day.

Each time, three things must be true. There's a `RuntimeError`. The folder `extracted` doesn't even exist. And there are two diary lines: the call, which we *did* pay for, and the refusal.

**If it fails:** the message tells you what's missing.

- If you see `ValidationError`, Pydantic noticed the problem, but nobody caught its error. Catch it, write in the diary, and raise a `RuntimeError`.
- If you see `DID NOT RAISE`, the answer wasn't checked at all.
- If you see `assert 1 == 2`, the diary line for the refusal is missing.

## 13. Half an answer isn't used

```python
def test_unfinished_answer_is_not_used(tmp_path):
    with pytest.raises(RuntimeError):
        ask(tmp_path, FakeSend(stop_reason="max_tokens"))
    assert not (tmp_path / "extracted").exists()
    assert events(tmp_path)[0]["outputs"]["stop_reason"] == "max_tokens"
```

Here the answer is *perfect*. Every card is good. Only the stop reason says `max_tokens`: the model ran out of room.

That's what makes this case so sneaky. Looking at the cards alone, you'd be happy. You'd never know that others were still to come. So we don't use it.

You don't have to write anything for this. `call_llm` looks at the stop reason and raises the error. You only need to let that error pass.

**If it fails with `DID NOT RAISE RuntimeError`:** you're probably not using `call_llm`, or something in your code catches its error.

## 14. No budget, no question

```python
def test_no_budget_means_no_call(tmp_path):
    send = FakeSend()
    with pytest.raises(RuntimeError):
        ask(tmp_path, send, max_usd=1.0, spent_usd=1.0)  # the whole dollar is already spent
    assert send.requests == []
    assert events(tmp_path)[0]["outputs"] == {"spent_usd": 1.0, "max_usd": 1.0}
```

The limit is one dollar, and that dollar has already been spent. The stand-in must not have been asked anything, and the diary must show both amounts.

This too is done by `call_llm`, but only if you tell it *two* things: the limit, and what has been spent. The second is easy to forget. Without it, everything seems to work, but every page starts counting from zero.

**If it fails with `DID NOT RAISE RuntimeError`:** check that you pass on both `max_usd` and `spent_usd`.

## 15. An alarm for the forms

```python
def test_every_box_on_the_form_is_required():
    schema = PageFindings.model_json_schema()
    for form in [schema, *schema["$defs"].values()]:
        if form["type"] == "object":
            assert form["additionalProperties"] is False
            assert form["required"] == list(form["properties"])
```

This last test is a different kind. It doesn't run your code. It looks at the forms, and it passed before any of the code was written. Its job is to go off later, when somebody changes a form.

Suppose you add a box next month and write `= None` behind it, as you often do in Python. In part 1 of the lecture we saw what that does: the box may now be skipped, and you can't tell "the page didn't say" from "the model overlooked it". Nothing would break. You'd just slowly get worse results.

So this test goes through all the forms, the big one and the small ones inside it. For each, it checks that extra boxes are forbidden, and that the list of required boxes is the same as the list of *all* boxes.

The line `if form["type"] == "object"` skips `LinkType`. That's a list of four choices and not a form, so it has no boxes.

**If it goes off:** look for `= None` or `default=` in the form you just changed.

## A trap in tests 12, 13 and 14

When `extract` was still empty, the line `with pytest.raises(RuntimeError)` was *satisfied*. An empty function raises `NotImplementedError`, and Python counts that as a kind of `RuntimeError`.

So why did these tests still fail? Because each of them also checks something else, such as the diary. That's a good habit for your own tests: don't only check that *an* error came. Check that the right things happened around it.

## Where this leaves us

When all of these pass, a file in `extracted/` means something. It means the call was allowed, the model finished, and the answer fits the form. Section 05 can build on that. What it can't rely on yet is that the quotes are real, and that's exactly where section 05 begins.

**If you'd like to experiment:** change the quote in `CONCEPT` to "The moon is made of cheese." and run the tests. They all pass. It's a good way to feel what's still missing.
