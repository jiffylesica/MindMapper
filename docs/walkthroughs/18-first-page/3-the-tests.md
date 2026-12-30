# Part 3: The tests

*Walkthrough 18 · [Overview](0-overview.md) · Previous: [Part 2](2-the-command.md)*

```bash
.venv/bin/python -m pytest tests/test_config.py tests/test_one_page.py -q
```

There are 19, and they pass. None of them uses the network or costs anything.

## The settings (9 tests)

```python
"""Tests for the settings: the real file is valid, and a bad one is refused."""
import pytest
from pydantic import ValidationError

from MindMap.config import CONFIG_FILE, load_settings


def test_the_real_settings_are_valid():
    settings = load_settings()
    assert settings.tasks.extract in settings.models
    assert "en.wikipedia.org" in settings.sites
```

This one checks your *real* settings file. So if you make a typing mistake in it, the tests tell you before a run does.

```python
def test_the_real_user_agent_names_us_without_an_email_address():
    user_agent = load_settings().politeness.user_agent
    assert user_agent.startswith("MindMapper/")
    assert "https://" in user_agent
    assert "@" not in user_agent
```

A small guard for a decision of yours: we say who we are, with a link, and without an email address.

```python
@pytest.mark.parametrize(
    ("line", "bad_line"),
    [
        ("max_usd = 1.0", "max_usd = -1.0"),
        ("max_usd = 1.0", "max_dollars = 1.0"),
        ("max_usd = 1.0", ""),
        ("seconds_before_search = 5.0", "seconds_before_search = 1.0"),
        ("input_usd_per_mtok = 4.0", "input_usd_per_mtok = 0.0"),
        ("inner_from = 0.3", "inner_from = 0.7"),
        ('extract = "claude-sonnet-5-6"', 'extract = "claude-sonet"'),
    ],
    ids=[
        "negative",
        "misspelled",
        "missing",
        "impolite",
        "free model",
        "rings in the wrong order",
        "unknown model",
    ],
)
def test_bad_settings_are_refused(tmp_path, line, bad_line):
    text = CONFIG_FILE.read_text(encoding="utf-8")
    assert line in text
    bad_file = tmp_path / "bad.toml"
    bad_file.write_text(text.replace(line, bad_line), encoding="utf-8")
    with pytest.raises(ValidationError):
        load_settings(bad_file)
```

Each run takes the real file, spoils one line, and expects a refusal. `assert line in text` looks odd, but it matters. If you change the limit in the real file to 2 dollars, the line to spoil isn't there any more. Then the test says so, and you update it here. Without that check, it would test an unspoiled file, and fail with a confusing message.

**If it fails:** `DID NOT RAISE` means that a bad setting was accepted.

## The command (10 tests)

```python
"""Tests for the one-page trial. No network and no money: the website and model are pretend."""
import json

import httpx
import pytest

from MindMap.config import load_settings
from MindMap.one_page import main, spent_so_far

URL = "https://en.wikipedia.org/wiki/Sourdough"
HTML = """<html><head><title>Sourdough</title></head><body><main><article><h1>Sourdough</h1>
<p>Bakers use a sourdough starter, a mix of flour and water that has been left to ferment.</p>
<p>The wild yeast in the starter makes the dough rise.</p></article></main></body></html>"""


def card(name, excerpt):
    return {
        "excerpt": excerpt,
        "definition": "What it is.",
        "name": name,
        "other_names": [],
        "said_by": None,
    }


ANSWER = {
    "concepts": [
        card("wild yeast", "The wild yeast in the starter makes the dough rise."),
        card("resting time", "It takes about seven days to make a starter."),
    ],
    "people": [],
    "links": [],
}
```

There's a small pretend page. The pretend model gives two cards: one with a real quote, and one with a sentence that isn't on the page.

```python
class PretendModel:
    def __init__(self):
        self.questions = 0

    def __call__(self, request):
        self.questions += 1
        return {
            "content": [{"type": "text", "text": json.dumps(ANSWER)}],
            "stop_reason": "end_turn",
            "usage": {"input_tokens": 1000, "output_tokens": 500},
        }
```

It counts how often it was asked. For most of these tests, that number is what matters.

```python
@pytest.fixture
def try_page(tmp_path):
    """Run the command in an empty folder, with a pretend website and a chosen budget."""

    def answer(request):
        if request.url.path == "/wiki/Sourdough":
            return httpx.Response(200, html=HTML)
        return httpx.Response(404)

    def run(send, *extra, topic="bread", url=URL, max_usd=1.0, settings=None):
        settings = settings or load_settings()
        settings.budget.max_usd = max_usd
        main(
            [url, "--topic", topic, *extra],
            run_dir=tmp_path,
            settings=settings,
            client=httpx.Client(
                transport=httpx.MockTransport(answer), headers={"User-Agent": "MindMapper/0.0"}
            ),
            send=send,
            sleep=lambda seconds: None,
        )

    return run
```

A **fixture** in pytest is something that's prepared for a test. This one gives each test a function that runs the command in an empty folder, with a pretend website, a chosen budget, and no waiting.

```python
def test_without_the_flag_the_model_is_not_asked(tmp_path, try_page, capsys):
    model = PretendModel()
    try_page(model, "--model", "claude-opus-5-6")
    assert model.questions == 0
    assert spent_so_far(tmp_path) == 0.0
    printed = capsys.readouterr().out
    assert "costs at most about $0.3" in printed
    assert "was not asked" in printed
```

**What could go wrong:** you only want to look at a page, and it costs money. This is the most important promise of the command. If it breaks, you see `assert 1 == 0`: the model was asked once.

```python
def test_with_the_flag_findings_and_rejections_are_shown(tmp_path, try_page, capsys):
    try_page(PretendModel(), "--ask-model")
    printed = capsys.readouterr().out
    kept, thrown_out = printed.split("THROWN OUT (1)")
    assert "wild yeast" in kept
    assert "resting time" not in kept
    assert "resting time" in thrown_out
    assert list((tmp_path / "verified").glob("*.json"))
```

The good card is shown under the findings, and the invented one under "thrown out". It must not be the other way round.

```python
def test_the_same_question_is_paid_for_once(tmp_path, try_page):
    model = PretendModel()
    try_page(model, "--ask-model")
    try_page(model, "--ask-model")
    assert model.questions == 1
    # 1000 tokens at 2 dollars per million, and 500 at 10
    assert spent_so_far(tmp_path) == pytest.approx(0.007)
```

Running it twice costs once. The amount is worked out by hand in the comment, so this also checks the sum.

```python
def test_a_question_that_could_go_over_the_limit_is_not_asked(tmp_path, try_page):
    model = PretendModel()
    with pytest.raises(RuntimeError, match="max_usd"):
        try_page(model, "--ask-model", max_usd=0.1)
    assert model.questions == 0
    last_line = (tmp_path / "trace.jsonl").read_text().splitlines()[-1]
    assert "over the budget" in json.loads(last_line)["decision"]
```

With a limit of 10 cents, a question that could cost 16 isn't asked. And the diary says so.

```python
def test_a_saved_answer_is_shown_even_without_budget(try_page, capsys):
    model = PretendModel()
    try_page(model, "--ask-model")
    capsys.readouterr()
    try_page(model, "--ask-model", max_usd=0.0)
    assert model.questions == 1
    assert "wild yeast" in capsys.readouterr().out
```

With no budget at all, an answer that's already paid for is still shown. My first version failed this.

```python
def test_earlier_tries_count_towards_the_limit(try_page):
    model = PretendModel()
    try_page(model, "--ask-model", max_usd=0.17)
    with pytest.raises(RuntimeError, match="max_usd"):
        try_page(model, "--ask-model", topic="yeast", max_usd=0.17)
    assert model.questions == 1
```

One question fits within the limit. After it, a second one doesn't, because the first has used part of the money. **If it fails** with `DID NOT RAISE`, the command has forgotten what was spent before.

```python
def test_a_site_that_is_not_in_the_settings_is_refused(try_page):
    with pytest.raises(RuntimeError, match="Site not in"):
        try_page(PretendModel(), url="https://elsewhere.example/page")
```

Only sites from your settings can be visited.

The last three are about choosing a model:

```python
def test_each_model_keeps_its_own_result(tmp_path, try_page):
    try_page(PretendModel(), "--ask-model")
    try_page(PretendModel(), "--ask-model", "--model", "claude-haiku-5-5")
    names = [file.stem.partition("-")[2] for file in (tmp_path / "by_model").glob("*.json")]
    assert sorted(names) == ["claude-haiku-5-5", "claude-sonnet-5-6"]
```

If one model's result replaced another's, you couldn't compare them.

```python
def test_a_page_that_is_too_long_for_the_price_is_refused(try_page):
    settings = load_settings()
    settings.models["claude-haiku-5-5"].max_input_tokens = 1000
    with pytest.raises(RuntimeError, match="too long"):
        try_page(PretendModel(), "--model", "claude-haiku-5-5", settings=settings)
```

**What could go wrong:** a very long page goes to a model that then charges five times as much, and our spending limit doesn't know. Here, the longest length is set so low that the small pretend page is too long.

```python
def test_an_unknown_model_is_refused(try_page):
    with pytest.raises(RuntimeError, match="Model not in"):
        try_page(PretendModel(), "--model", "claude-sonet")
```

A typing mistake in the name must be an error. It mustn't quietly pick some other model.

## Where this leaves us

I broke the code on purpose in 9 ways, and the tests noticed 8. The ninth removed the check for unknown sites in `one_page.py`. Nothing changed, because `fetch` has the same check. Two guards for one door are fine here.

What no test can tell you is what a real page and a real model will do. That's what the command is for.

**Back to:** [how to run it](0-overview.md)
