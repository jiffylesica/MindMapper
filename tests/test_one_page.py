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


def test_without_the_flag_the_model_is_not_asked(tmp_path, try_page, capsys):
    model = PretendModel()
    try_page(model, "--model", "claude-opus-5-6")
    assert model.questions == 0
    assert spent_so_far(tmp_path) == 0.0
    printed = capsys.readouterr().out
    assert "costs at most about $0.3" in printed
    assert "was not asked" in printed


def test_with_the_flag_findings_and_rejections_are_shown(tmp_path, try_page, capsys):
    try_page(PretendModel(), "--ask-model")
    printed = capsys.readouterr().out
    kept, thrown_out = printed.split("THROWN OUT (1)")
    assert "wild yeast" in kept
    assert "resting time" not in kept
    assert "resting time" in thrown_out
    assert list((tmp_path / "verified").glob("*.json"))


def test_the_same_question_is_paid_for_once(tmp_path, try_page):
    model = PretendModel()
    try_page(model, "--ask-model")
    try_page(model, "--ask-model")
    assert model.questions == 1
    # 1000 tokens at 2 dollars per million, and 500 at 10
    assert spent_so_far(tmp_path) == pytest.approx(0.007)


def test_a_question_that_could_go_over_the_limit_is_not_asked(tmp_path, try_page):
    model = PretendModel()
    with pytest.raises(RuntimeError, match="max_usd"):
        try_page(model, "--ask-model", max_usd=0.1)
    assert model.questions == 0
    last_line = (tmp_path / "trace.jsonl").read_text().splitlines()[-1]
    assert "over the budget" in json.loads(last_line)["decision"]


def test_a_saved_answer_is_shown_even_without_budget(try_page, capsys):
    model = PretendModel()
    try_page(model, "--ask-model")
    capsys.readouterr()
    try_page(model, "--ask-model", max_usd=0.0)
    assert model.questions == 1
    assert "wild yeast" in capsys.readouterr().out


def test_earlier_tries_count_towards_the_limit(try_page):
    model = PretendModel()
    try_page(model, "--ask-model", max_usd=0.17)
    with pytest.raises(RuntimeError, match="max_usd"):
        try_page(model, "--ask-model", topic="yeast", max_usd=0.17)
    assert model.questions == 1


def test_a_site_that_is_not_in_the_settings_is_refused(try_page):
    with pytest.raises(RuntimeError, match="Site not in"):
        try_page(PretendModel(), url="https://elsewhere.example/page")


def test_each_model_keeps_its_own_result(tmp_path, try_page):
    try_page(PretendModel(), "--ask-model")
    try_page(PretendModel(), "--ask-model", "--model", "claude-haiku-5-5")
    names = [file.stem.partition("-")[2] for file in (tmp_path / "by_model").glob("*.json")]
    assert sorted(names) == ["claude-haiku-5-5", "claude-sonnet-5-6"]


def test_a_page_that_is_too_long_for_the_price_is_refused(try_page):
    settings = load_settings()
    settings.models["claude-haiku-5-5"].max_input_tokens = 1000
    with pytest.raises(RuntimeError, match="too long"):
        try_page(PretendModel(), "--model", "claude-haiku-5-5", settings=settings)


def test_an_unknown_model_is_refused(try_page):
    with pytest.raises(RuntimeError, match="Model not in"):
        try_page(PretendModel(), "--model", "claude-sonet")
