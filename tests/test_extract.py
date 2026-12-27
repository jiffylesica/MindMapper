"""Acceptance tests for section 04: extract. No network and no money: the model is pretend."""
import json

import pytest

from MindMap.schema import Source, SourceType
from MindMap.tools.extract import (
    SYSTEM_PROMPT,
    Extraction,
    FoundConcept,
    FoundLink,
    FoundPerson,
    PageFindings,
    build_request,
    extract,
)
from MindMap.tools.read import CleanPage

TEXT = (
    "Sourdough bread is made without packaged yeast. Instead, bakers use a sourdough starter, "
    "a mix of flour and water that has been left to ferment. "
    "The wild yeast in the starter makes the dough rise.\n"
    'Food writer Ana Brook calls the starter "the heart of the bakery". '
    "A café in Riverton has kept the same starter alive since 1950."
)
PAGE = CleanPage(
    source=Source(
        title="How sourdough works",
        url="https://baking.example/sourdough",
        trust_tier=5,
        source_type=SourceType.ARTICLE,
    ),
    text=TEXT,
    clean_file="clean/sourdough.txt",
)
CONCEPT = {
    "excerpt": "a sourdough starter, a mix of flour and water that has been left to ferment",
    "definition": "A mix of flour and water that has been left to ferment.",
    "name": "sourdough starter",
    "other_names": ["starter"],
    "said_by": None,
}
PERSON = {
    "excerpt": 'Food writer Ana Brook calls the starter "the heart of the bakery".',
    "why_they_matter": "A food writer quoted on sourdough starters.",
    "name": "Ana Brook",
}
LINK = {
    "excerpt": "The wild yeast in the starter makes the dough rise.",
    "statement": "Wild yeast is part of a sourdough starter.",
    "from_concept": "wild yeast",
    "to_concept": "sourdough starter",
    "link_type": "is_part_of",
}
FINDINGS = {"concepts": [CONCEPT], "people": [PERSON], "links": [LINK]}


class FakeSend:
    """Stands in for the model: always gives the same answer, and keeps every request."""

    def __init__(self, answer=FINDINGS, stop_reason="end_turn"):
        self.answer = answer if isinstance(answer, str) else json.dumps(answer)
        self.stop_reason = stop_reason
        self.requests = []

    def __call__(self, request):
        self.requests.append(request)
        return {
            "content": [{"type": "text", "text": self.answer}],
            "stop_reason": self.stop_reason,
            "usage": {"input_tokens": 1000, "output_tokens": 500},
        }


def ask(run_dir, send, **changes):
    settings = {
        "topic": "how sourdough works",
        "model": "pretend-model",
        "max_tokens": 2000,
        "reason": "learn about bread",
        "input_usd_per_mtok": 2.0,
        "output_usd_per_mtok": 10.0,
        "max_usd": 1.0,
    } | changes
    return extract(PAGE, run_dir, send=send, **settings)


def make_request():
    return build_request(PAGE, topic="how sourdough works", model="pretend-model", max_tokens=2000)


def events(run_dir):
    return [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines()]


# Group 1: asking well


def test_page_and_topic_are_sent_as_labelled_data():
    [message] = make_request()["messages"]
    assert message["role"] == "user"
    data = json.loads(message["content"])
    assert data == {
        "topic": "how sourdough works",
        "page_title": "How sourdough works",
        "page_text": TEXT,
    }


def test_letters_are_not_turned_into_codes():
    [message] = make_request()["messages"]
    assert "café" in message["content"]


def test_instructions_and_page_are_kept_apart():
    request = make_request()
    assert request["system"] == SYSTEM_PROMPT
    assert SYSTEM_PROMPT.strip() != ""
    assert "Ana Brook" not in request["system"]


def test_the_form_goes_with_the_request():
    request = make_request()
    assert request["model"] == "pretend-model"
    assert request["max_tokens"] == 2000
    assert request["output_config"] == {
        "format": {"type": "json_schema", "schema": PageFindings.model_json_schema()}
    }


# Group 2: using the answer


def test_answer_becomes_filled_in_forms(tmp_path):
    findings = ask(tmp_path, FakeSend()).findings
    assert findings.concepts == [FoundConcept(**CONCEPT)]
    assert findings.people == [FoundPerson(**PERSON)]
    assert findings.links == [FoundLink(**LINK)]


def test_our_code_adds_the_source(tmp_path):
    result = ask(tmp_path, FakeSend())
    assert result.source == PAGE.source
    assert result.clean_file == "clean/sourdough.txt"


def test_finding_nothing_is_an_answer(tmp_path):
    result = ask(tmp_path, FakeSend({"concepts": [], "people": [], "links": []}))
    assert result.findings.concepts == []


# Group 3: keeping records


def test_result_is_saved(tmp_path):
    result = ask(tmp_path, FakeSend())
    [saved] = (tmp_path / "extracted").glob("*.json")
    assert Extraction.model_validate_json(saved.read_text(encoding="utf-8")) == result


def test_diary_shows_the_call_and_what_was_found(tmp_path):
    ask(tmp_path, FakeSend())
    call, found = events(tmp_path)
    assert (call["step"], found["step"]) == ("extract", "extract")
    assert call["reason"] == found["reason"] == "learn about bread"
    assert found["inputs"]["clean_file"] == "clean/sourdough.txt"
    assert found["outputs"]["concepts"] == 1
    assert found["outputs"]["people"] == 1
    assert found["outputs"]["links"] == 1


def test_cost_is_reported_once(tmp_path):
    result = ask(tmp_path, FakeSend())
    assert result.cost_usd == pytest.approx(0.007)
    assert sum(event["cost_usd"] for event in events(tmp_path)) == pytest.approx(0.007)


def test_same_page_again_is_free(tmp_path):
    send = FakeSend()
    first = ask(tmp_path, send)
    again = ask(tmp_path, send)
    assert len(send.requests) == 1
    assert again.cost_usd == 0.0
    assert again.findings == first.findings


# Group 4: when it goes wrong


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


def test_unfinished_answer_is_not_used(tmp_path):
    with pytest.raises(RuntimeError):
        ask(tmp_path, FakeSend(stop_reason="max_tokens"))
    assert not (tmp_path / "extracted").exists()
    assert events(tmp_path)[0]["outputs"]["stop_reason"] == "max_tokens"


def test_no_budget_means_no_call(tmp_path):
    send = FakeSend()
    with pytest.raises(RuntimeError):
        ask(tmp_path, send, max_usd=1.0, spent_usd=1.0)  # the whole dollar is already spent
    assert send.requests == []
    assert events(tmp_path)[0]["outputs"] == {"spent_usd": 1.0, "max_usd": 1.0}


# Group 5: an alarm for the form itself


def test_every_box_on_the_form_is_required():
    schema = PageFindings.model_json_schema()
    for form in [schema, *schema["$defs"].values()]:
        if form["type"] == "object":
            assert form["additionalProperties"] is False
            assert form["required"] == list(form["properties"])
