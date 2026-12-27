# Part 3: A good answer

*Walkthrough 04 · [Overview](../04-extract-tests.md) · Previous: [Part 2](2-asking.md) · Next: [Part 4, The diary and the bill](4-diary-and-bill.md)*

Now the stand-in gives a good answer. These four tests follow it: from text, to real cards, with a source, to a file on disk. They pass when the main path of `extract` is written.

## 5. Text becomes real cards

```python
def test_answer_becomes_filled_in_forms(tmp_path):
    findings = ask(tmp_path, FakeSend()).findings
    assert findings.concepts == [FoundConcept(**CONCEPT)]
    assert findings.people == [FoundPerson(**PERSON)]
    assert findings.links == [FoundLink(**LINK)]
```

The model's answer is one long piece of text. After `extract`, it should be a list of `FoundConcept` objects that you can use: `concept.name`, `concept.excerpt`.

The test makes the card that we expect with `FoundConcept(**CONCEPT)`. The two stars pour the dictionary into the boxes, so this is the same as writing `FoundConcept(excerpt=..., definition=..., name=...)`. Two cards are equal if every box is equal.

**If it fails** and the message shows `{'excerpt': ...` on one side and `FoundConcept(...` on the other, you've returned plain dictionaries. That happens if you use `json.loads` and stop there. It may look harmless, but it means that nothing was *checked*.

## 6. Our code adds the source

```python
def test_our_code_adds_the_source(tmp_path):
    result = ask(tmp_path, FakeSend())
    assert result.source == PAGE.source
    assert result.clean_file == "clean/sourdough.txt"
```

Look back at the prepared answer in part 1. There's no address in it anywhere. So if the result has the right source, it can only have come from the page that *we* passed in. That's what we want: the model never touches it.

`clean_file` is there so that section 05 can find the text again, when it checks the quotes.

**If it fails:** you've probably filled in the source from somewhere else. It should simply be `page.source`.

## 7. Finding nothing is a good answer

```python
def test_finding_nothing_is_an_answer(tmp_path):
    result = ask(tmp_path, FakeSend({"concepts": [], "people": [], "links": []}))
    assert result.findings.concepts == []
```

This time the stand-in returns three empty lists, as a model should for a page that has nothing to do with the topic.

It's tempting to treat that as a problem: "no concepts, so something must have gone wrong". But then every page that isn't relevant would stop your run. The test makes sure that an empty result passes through quietly.

**If it fails with your own error message:** there's a check in your code for empty lists. Take it out.

## 8. The result is on disk

```python
def test_result_is_saved(tmp_path):
    result = ask(tmp_path, FakeSend())
    [saved] = (tmp_path / "extracted").glob("*.json")
    assert Extraction.model_validate_json(saved.read_text(encoding="utf-8")) == result
```

There must be exactly one file in `extracted/`. The test reads it, turns it back into an `Extraction`, and compares it with what `extract` returned. They must be equal.

That's a stronger check than "there is a file". It proves that nothing was lost or changed on the way to disk: not the é, not the quotation marks, not the empty `said_by`.

**If it fails:** `not enough values to unpack (expected 1, got 0)` means that there's no file.

## Where this leaves us

A good answer now becomes checked cards, with a source that the model never touched, and a file that you can read back later. What's still missing is the story of how it got there.

**Next:** [Part 4, The diary and the bill](4-diary-and-bill.md)
