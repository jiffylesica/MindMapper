# Part 2: Asking

*Walkthrough 04 · [Overview](../04-extract-tests.md) · Previous: [Part 1](1-forms-and-stand-in.md) · Next: [Part 3, A good answer](3-a-good-answer.md)*

These four tests look at the question *before* it's sent. A mistake here is hard to notice later, because the model will still answer something. It will just be a worse answer, and you won't know why.

They all use `build_request`, so they depend only on that function and on `SYSTEM_PROMPT`.

## 1. The page goes in a labelled box

In part 3 of the lecture, we saw why we don't glue the page to our own words. The page goes in a JSON box, with a label. This test opens the box and looks inside.

```python
def test_page_and_topic_are_sent_as_labelled_data():
    [message] = make_request()["messages"]
    assert message["role"] == "user"
    data = json.loads(message["content"])
    assert data == {
        "topic": "how sourdough works",
        "page_title": "How sourdough works",
        "page_text": TEXT,
    }
```

First, `[message] = ...` takes the one message out of the list. If there were two, or none, this line would fail. Then `json.loads` unpacks the content. That already proves something: if the content weren't JSON, it couldn't be unpacked.

Then comes the real check. There must be exactly three things in the box, with these labels. And `page_text` must be *exactly* the text of our page, including the line break, the quotation marks and the é.

**If it fails:** `JSONDecodeError: Expecting value: line 1 column 1 (char 0)` means that you sent the bare text, without a box.

## 2. Letters stay letters

```python
def test_letters_are_not_turned_into_codes():
    [message] = make_request()["messages"]
    assert "café" in message["content"]
```

This looks like it repeats test 1, but it catches something that test 1 can't see.

JSON is allowed to write "café" as `caf\u00e9`. When test 1 unpacks the box, that code turns back into "café", and everything looks fine. But the model doesn't unpack anything. It sees the text as it was sent. So this test looks at the content *without* unpacking it.

It matters because the model has to copy sentences letter by letter. We want it to see what a person sees.

**If it fails:** you probably forgot `ensure_ascii=False` in `json.dumps`.

## 3. Our instructions and the page stay apart

```python
def test_instructions_and_page_are_kept_apart():
    request = make_request()
    assert request["system"] == SYSTEM_PROMPT
    assert SYSTEM_PROMPT.strip() != ""
    assert "Ana Brook" not in request["system"]
```

The `system` part of a request is where *our* instructions go. The page must never end up there, because anything in that place counts as coming from us.

The first check says that `system` is our instructions and nothing else. The second says that there *are* instructions: `.strip()` removes spaces, so a text of only spaces doesn't count. The third looks for a name that's only on the page. If it shows up here, the page has leaked in.

**If it fails with `assert '' != ''`:** `SYSTEM_PROMPT` is still empty.

This test can't judge what you wrote. Any text will do.

## 4. The form goes along

```python
def test_the_form_goes_with_the_request():
    request = make_request()
    assert request["model"] == "pretend-model"
    assert request["max_tokens"] == 2000
    assert request["output_config"] == {
        "format": {"type": "json_schema", "schema": PageFindings.model_json_schema()}
    }
```

The model name and the length limit must be passed on unchanged. And `output_config` must hold the form, made from `PageFindings`.

The nested dictionaries look fussy, but that's the shape the API asks for: a `format`, which has a `type` and a `schema`. If one of those words is wrong, the real API would refuse the request, and we'd only find out on the first paid call.

**If it fails:** `KeyError: 'output_config'` means the form isn't there at all. Without it, the model would answer in its own style, and we'd be back at the chat message.

## Where this leaves us

When these four pass, you know that a model would get everything it needs: the topic, the page exactly as it is, our instructions in their own place, and the form. You can also look at it yourself. `build_request` sends nothing, so you can print what it returns.

**Next:** [Part 3, A good answer](3-a-good-answer.md)
