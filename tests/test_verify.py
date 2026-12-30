"""Acceptance tests for section 05, first half: verify. No model, no network."""
import json

import pytest

from MindMap.pipeline.verify import find_on_page, other_name_is_on_page, verify
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import Extraction, PageFindings

TEXT = (
    "Sourdough bread is made without packaged yeast. Instead, bakers use a sourdough starter, "
    "a mix of flour and water[1] that has been left to ferment. "
    "The wild yeast in the starter makes the dough rise.\n"
    'Food writer Ana Brook calls the starter “the heart of the bakery”. '
    "Bakers can’t hurry it: the dough grew by 3.5 cm between 9–11 in the morning."
)
CONCEPT = {
    "excerpt": "a mix of flour and water that has been left to ferment",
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
INVENTED = "It takes about seven days to make a starter."


def check(run_dir, concepts=(), people=(), links=()):
    """Save the page as `read` would, and verify the given findings against it."""
    (run_dir / "clean").mkdir(parents=True, exist_ok=True)
    (run_dir / "clean" / "sourdough.txt").write_text(TEXT, encoding="utf-8")
    extraction = Extraction(
        source=Source(
            title="How sourdough works",
            url="https://baking.example/sourdough",
            trust_tier=5,
            source_type=SourceType.ARTICLE,
        ),
        clean_file="clean/sourdough.txt",
        findings=PageFindings.model_validate(
            {"concepts": list(concepts), "people": list(people), "links": list(links)}
        ),
        cost_usd=0.0,
    )
    return verify(extraction, run_dir, reason="learn about bread")


# Group 1: is the quote on the page?


@pytest.mark.parametrize(
    "quote",
    [
        "The wild yeast in the starter makes the dough rise.",
        "the Wild Yeast in the starter",
        "makes the\n dough   rise",
        "flour and water that has been left to ferment",
        'the starter "the heart of the bakery"',
        "Bakers can't hurry it",
        "between 9-11 in the morning.",
    ],
    ids=["exact", "capitals", "spacing", "footnote", "quote marks", "apostrophe", "dash, at the end"],
)
def test_same_words_are_found(quote):
    assert find_on_page(quote, TEXT) is not None


@pytest.mark.parametrize(
    "quote",
    [
        INVENTED,
        "The yeast in the starter makes the dough rise.",
        "The wild yeast makes the dough rise.",
        "The wild yeast ... makes the dough rise.",
        "Sourdough bread is made with",
        "Bakers can",
        "the dough grew by 3",
        "Instead bakers use a sourdough starter",
        "",
    ],
    ids=[
        "invented",
        "a word left out",
        "a part left out",
        "a part replaced by dots",
        "half a word",
        "half of can't",
        "half a number",
        "a comma left out",
        "nothing",
    ],
)
def test_other_words_are_not_found(quote):
    assert find_on_page(quote, TEXT) is None


def test_the_pages_own_words_come_back():
    found = find_on_page("A MIX of flour  and water that has", TEXT)
    assert found == "a mix of flour and water[1] that has"
    assert found in TEXT


@pytest.mark.parametrize("name", ["baker", "dish", "pastry"])
def test_other_name_may_be_in_the_plural_on_the_page(name):
    assert other_name_is_on_page(name, "Bakers fill their dishes with pastries.")


@pytest.mark.parametrize("name", ["bake", "pastr"])
def test_part_of_a_word_is_not_an_other_name(name):
    assert not other_name_is_on_page(name, "Bakers fill their dishes with pastries.")


# Group 2: what stays and what goes


def test_supported_findings_stay(tmp_path):
    result = check(tmp_path, [CONCEPT], [PERSON], [LINK])
    assert [concept.name for concept in result.findings.concepts] == ["sourdough starter"]
    assert [person.name for person in result.findings.people] == ["Ana Brook"]
    assert [link.from_concept for link in result.findings.links] == ["wild yeast"]
    assert result.rejected == []


def test_kept_excerpts_are_really_on_the_page(tmp_path):
    # CONCEPT leaves out a footnote mark, and PERSON has straight quote marks.
    capitals = {"excerpt": LINK["excerpt"].upper()}
    findings = check(tmp_path, [CONCEPT], [PERSON], [LINK | capitals]).findings
    for item in [*findings.concepts, *findings.people, *findings.links]:
        assert item.excerpt in TEXT


@pytest.mark.parametrize(
    ("quote", "problem"),
    [
        (INVENTED, "the quote is not on the page"),
        ("the dough", "the quote is too short to prove anything"),
    ],
    ids=["invented", "too short"],
)
def test_items_without_proof_go(tmp_path, quote, problem):
    bad = {"excerpt": quote}
    result = check(tmp_path, [CONCEPT | bad, CONCEPT], [PERSON | bad], [LINK | bad])
    assert len(result.findings.concepts) == 1  # the good one stays
    assert result.findings.people == []
    assert result.findings.links == []
    assert [item.kind for item in result.rejected] == ["concept", "person", "link"]
    assert {item.problem for item in result.rejected} == {problem}


def test_three_words_are_enough(tmp_path):
    result = check(tmp_path, [CONCEPT | {"excerpt": "the dough rise"}])
    assert len(result.findings.concepts) == 1


def test_person_whose_name_is_not_on_the_page_goes(tmp_path):
    result = check(tmp_path, people=[PERSON | {"name": "Anna Brook"}])
    assert result.findings.people == []
    assert [(item.kind, item.text) for item in result.rejected] == [("person", "Anna Brook")]


def test_a_persons_name_may_not_be_in_the_plural(tmp_path):
    result = check(tmp_path, people=[PERSON | {"name": "Baker"}])  # the page says "Bakers"
    assert result.findings.people == []


def test_invented_details_go_but_the_concept_stays(tmp_path):
    details = {"other_names": ["starter", "baker", "levain"], "said_by": "Louis Pasteur"}
    result = check(tmp_path, [CONCEPT | details])
    [concept] = result.findings.concepts
    assert concept.other_names == ["starter", "baker"]  # the page says "Bakers"
    assert concept.said_by is None
    assert [(item.kind, item.text) for item in result.rejected] == [
        ("other_name", "levain"),
        ("said_by", "Louis Pasteur"),
    ]


def test_speaker_who_is_on_the_page_stays(tmp_path):
    [concept] = check(tmp_path, [CONCEPT | {"said_by": "Ana Brook"}]).findings.concepts
    assert concept.said_by == "Ana Brook"


# Group 3: saved and written down


def test_result_is_saved_with_its_source(tmp_path):
    result = check(tmp_path, [CONCEPT])
    assert result.source.url == "https://baking.example/sourdough"
    saved = (tmp_path / "verified" / "sourdough.json").read_text(encoding="utf-8")
    assert type(result).model_validate_json(saved) == result


def test_diary_says_what_was_rejected_and_why(tmp_path):
    check(tmp_path, [CONCEPT, CONCEPT | {"name": "seven days", "excerpt": INVENTED}])
    [line] = (tmp_path / "trace.jsonl").read_text().splitlines()
    event = json.loads(line)
    assert (event["step"], event["decided_by"]) == ("verify", "code")
    assert event["reason"] == "learn about bread"
    assert event["inputs"] == {"clean_file": "clean/sourdough.txt"}
    assert event["outputs"]["concepts"] == 1
    assert event["outputs"]["rejected"] == [
        {
            "kind": "concept",
            "name": "seven days",
            "text": INVENTED,
            "problem": "the quote is not on the page",
        }
    ]
