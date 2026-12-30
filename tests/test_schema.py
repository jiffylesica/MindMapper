"""Acceptance tests for section 01: the ontology schema.

They fail (ImportError first) until you write src/MindMap/schema.py.
Spec: docs/lectures/01-ontology-schema/0-overview.md. Fixtures: fixtures/toy/.
"""
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from MindMap.schema import (
    Claim,
    Concept,
    Definition,
    FieldSummary,
    Link,
    LinkType,
    Person,
    Ring,
    Source,
    SourceType,
)

FIXTURES = Path(__file__).parent.parent / "fixtures" / "toy"


def load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


# ---------- enums ----------

def test_ring_values():
    assert {r.value for r in Ring} == {"core", "inner", "outer"}


def test_link_types_are_exactly_four():
    assert {t.value for t in LinkType} == {
        "is_a_kind_of",
        "is_part_of",
        "is_used_for",
        "is_related_to",
    }


def test_source_types():
    assert {t.value for t in SourceType} == {"reference", "glossary", "article", "paper", "dataset"}


# ---------- valid fixtures load ----------

@pytest.mark.parametrize(
    ("model", "fixture"),
    [
        (Source, "source_valid.json"),
        (Definition, "definition_valid.json"),
        (Claim, "claim_valid.json"),
        (Concept, "concept_valid.json"),
        (Concept, "concept_contested.json"),
        (Person, "person_valid.json"),
        (Link, "link_valid.json"),
        (FieldSummary, "field_summary_valid.json"),
    ],
)
def test_valid_fixture_loads_and_round_trips(model, fixture):
    obj = model.model_validate(load(fixture))
    again = model.model_validate_json(obj.model_dump_json())
    assert again == obj


def test_concept_defaults_for_a_bare_concept():
    c = Concept(name="wheel")
    assert c.other_names == []
    assert c.ring is None
    assert c.importance == 0.0
    assert c.definitions == []
    assert c.plain_english is None
    assert c.contested is False


# ---------- Concept rules ----------

def test_concept_ring_must_be_a_known_ring():
    data = load("concept_valid.json") | {"ring": "middle"}
    with pytest.raises(ValidationError):
        Concept.model_validate(data)


@pytest.mark.parametrize("bad", [-0.1, 1.1])
def test_importance_must_be_between_0_and_1(bad):
    with pytest.raises(ValidationError):
        Concept.model_validate(load("concept_valid.json") | {"importance": bad})


def test_empty_name_rejected():
    with pytest.raises(ValidationError):
        Concept.model_validate(load("concept_valid.json") | {"name": ""})


def test_contested_needs_at_least_two_definitions():
    data = load("concept_valid.json") | {"contested": True}  # only one definition
    with pytest.raises(ValidationError):
        Concept.model_validate(data)


def test_plain_english_needs_a_sourced_definition():
    data = load("concept_valid.json") | {"definitions": []}
    with pytest.raises(ValidationError):
        Concept.model_validate(data)


def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError):
        Concept.model_validate(load("concept_valid.json") | {"colour": "red"})


# ---------- Definition and Source rules ----------

@pytest.mark.parametrize("bad", [0, 8])
def test_trust_tier_range_on_definition(bad):
    with pytest.raises(ValidationError):
        Definition.model_validate(load("definition_valid.json") | {"trust_tier": bad})


@pytest.mark.parametrize("bad", [0, 8])
def test_trust_tier_range_on_source(bad):
    with pytest.raises(ValidationError):
        Source.model_validate(load("source_valid.json") | {"trust_tier": bad})


@pytest.mark.parametrize("good", [1, 7])
def test_lowest_and_highest_trust_tiers_are_accepted(good):
    source = Source.model_validate(load("source_valid.json") | {"trust_tier": good})
    definition = Definition.model_validate(load("definition_valid.json") | {"trust_tier": good})
    assert source.trust_tier == good
    assert definition.trust_tier == good


def test_definition_without_source_url_rejected():
    data = load("definition_valid.json")
    del data["source_url"]
    with pytest.raises(ValidationError):
        Definition.model_validate(data)


def test_definition_without_excerpt_rejected():
    data = load("definition_valid.json")
    del data["excerpt"]
    with pytest.raises(ValidationError):
        Definition.model_validate(data)


def test_source_url_must_be_http_or_https():
    with pytest.raises(ValidationError):
        Source.model_validate(load("source_valid.json") | {"url": "ftp://example.org/x"})


def test_source_type_must_be_known():
    with pytest.raises(ValidationError):
        Source.model_validate(load("source_valid.json") | {"source_type": "blog"})


def test_source_date_is_parsed_to_a_date():
    s = Source.model_validate(load("source_valid.json"))
    assert (s.date.year, s.date.month, s.date.day) == (2024, 5, 1)


# ---------- "no claim without a source" ----------

@pytest.mark.parametrize("field", ["statement", "source_url", "excerpt"])
def test_claim_needs_all_three_parts_non_empty(field):
    with pytest.raises(ValidationError):
        Claim.model_validate(load("claim_valid.json") | {field: ""})


def test_person_needs_at_least_one_sourced_reason():
    with pytest.raises(ValidationError):
        Person.model_validate(load("person_valid.json") | {"why_they_matter": []})


def test_link_carries_a_claim():
    data = load("link_valid.json")
    del data["claim"]
    with pytest.raises(ValidationError):
        Link.model_validate(data)


def test_link_type_must_be_one_of_four():
    with pytest.raises(ValidationError):
        Link.model_validate(load("link_valid.json") | {"link_type": "is_the_opposite_of"})


def test_link_cannot_point_at_itself():
    with pytest.raises(ValidationError):
        Link.model_validate(load("link_valid.json") | {"to_concept": "brake"})


def test_field_summary_needs_core_concepts():
    with pytest.raises(ValidationError):
        FieldSummary.model_validate(load("field_summary_valid.json") | {"core_concepts": []})
