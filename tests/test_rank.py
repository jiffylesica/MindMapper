"""Acceptance tests for section 06, second half: scores and rings. No model, no network."""
import json

import pytest

from MindMap.config import MapSettings
from MindMap.pipeline.merge import MergedFindings
from MindMap.pipeline.rank import RankedMap, rank
from MindMap.schema import Claim, Concept, Definition, Link, Person

SETTINGS = MapSettings(
    pages_weight=0.7,
    core_from=0.6,
    inner_from=0.3,
    shown_from=0.1,
    max_core=7,
    max_inner=18,
    max_outer=20,
    max_people=10,
)


def concept(name, pages):
    """A concept that is defined on this many different pages."""
    definitions = [
        Definition(
            text="What it is.",
            excerpt="what it really is",
            source_url=f"https://page{number}.example/",
            trust_tier=5,
        )
        for number in range(pages)
    ]
    return Concept(name=name, definitions=definitions)


def claim(site="a"):
    return Claim(statement="It says so.", source_url=f"https://{site}.example/", excerpt="so it is")


def link(start, end, site="a"):
    return Link(from_concept=start, to_concept=end, link_type="is_part_of", claim=claim(site))


def person(name, pages=1):
    return Person(name=name, why_they_matter=[claim(f"page{number}") for number in range(pages)])


def rank_them(run_dir, concepts, links=(), people=(), **changes):
    """Rank concepts given as {name: number of pages}."""
    merged = MergedFindings(
        concepts=[concept(name, pages) for name, pages in concepts.items()],
        people=list(people),
        links=list(links),
    )
    settings = SETTINGS.model_copy(update=changes)
    return rank(merged, run_dir, settings=settings, reason="map bread")


def scores(result):
    return {item.name: item.importance for item in result.placements}


def rings(result):
    return {item.name: item.ring and item.ring.value for item in result.placements}


# Group 1: the score


def test_score_is_mostly_pages_and_partly_links(tmp_path):
    result = rank_them(
        tmp_path,
        {"yeast": 10, "dough": 5, "salt": 2},
        [link("dough", "yeast"), link("dough", "salt")],
    )
    # pages: 10 is the most. neighbours: dough has the most, 2.
    assert scores(result) == {
        "yeast": 0.85,  # 0.7 * 10/10 + 0.3 * 1/2
        "dough": 0.65,  # 0.7 * 5/10 + 0.3 * 2/2
        "salt": 0.29,  # 0.7 * 2/10 + 0.3 * 1/2
    }


def test_weight_comes_from_the_settings(tmp_path):
    result = rank_them(
        tmp_path, {"yeast": 4, "dough": 1, "salt": 1}, [link("dough", "salt")], pages_weight=0.0
    )
    assert scores(result) == {"dough": 1.0, "salt": 1.0, "yeast": 0.0}


def test_two_definitions_from_one_page_count_as_one_page(tmp_path):
    twice = concept("yeast", 1)
    twice.definitions.append(twice.definitions[0].model_copy(update={"text": "In other words."}))
    merged = MergedFindings(concepts=[twice], people=[], links=[])
    result = rank(merged, tmp_path, settings=SETTINGS, reason="map bread")
    assert result.placements[0].pages == 1


def test_without_any_links_only_pages_count(tmp_path):
    assert scores(rank_them(tmp_path, {"yeast": 4, "salt": 2})) == {"yeast": 0.7, "salt": 0.35}


def test_equal_scores_are_ordered_by_name(tmp_path):
    result = rank_them(tmp_path, {"Yeast": 1, "dough": 1, "salt": 1})
    assert [item.name for item in result.placements] == ["dough", "salt", "Yeast"]


def test_with_equal_scores_more_pages_come_first(tmp_path):
    links = [link("dough", "yeast"), link("dough", "salt")]
    result = rank_them(tmp_path, {"dough": 1, "salt": 1, "yeast": 2}, links, pages_weight=0.5)
    assert [(item.name, item.importance) for item in result.placements] == [
        ("yeast", 0.75),  # 0.5 * 2/2 + 0.5 * 1/2
        ("dough", 0.75),  # 0.5 * 1/2 + 0.5 * 2/2
        ("salt", 0.5),
    ]


def test_an_idea_without_any_definition_scores_zero(tmp_path):
    assert scores(rank_them(tmp_path, {"yeast": 0})) == {"yeast": 0.0}


# Group 2: the rings


def test_the_score_decides_the_ring(tmp_path):
    # Without links, the score is 0.7 * pages / 100. The numbers sit on both sides of each limit.
    result = rank_them(
        tmp_path,
        {"a": 100, "b": 86, "c": 85, "d": 43, "e": 42, "f": 15, "g": 14},
    )
    assert rings(result) == {
        "a": "core",
        "b": "core",  # 0.602
        "c": "inner",  # 0.595
        "d": "inner",  # 0.301
        "e": "outer",  # 0.294
        "f": "outer",  # 0.105
        "g": None,  # 0.098
    }


def test_a_score_exactly_on_the_limit_is_in(tmp_path):
    result = rank_them(tmp_path, {"a": 10, "b": 5}, core_from=0.7, inner_from=0.35)
    assert rings(result) == {"a": "core", "b": "inner"}


def test_a_full_ring_moves_the_lowest_scores_outward(tmp_path):
    result = rank_them(
        tmp_path,
        {"a": 100, "b": 99, "c": 98, "d": 97, "e": 96},
        max_core=2,
        max_inner=1,
        max_outer=1,
    )
    assert rings(result) == {"a": "core", "b": "core", "c": "inner", "d": "outer", "e": None}
    assert [item.why for item in result.placements] == [
        "by its score",
        "by its score",
        "moved outward: core full",
        "moved outward: core and inner full",
        "left out: every ring is full",
    ]


def test_an_idea_with_a_low_score_is_left_out_with_a_reason(tmp_path):
    result = rank_them(tmp_path, {"yeast": 100, "crumb": 1})
    assert [item.name for item in result.concepts] == ["yeast"]
    assert result.placements[1].model_dump() == {
        "name": "crumb",
        "pages": 1,
        "neighbours": 0,
        "importance": 0.007,
        "ring": None,
        "why": "left out: the score is too low",
    }


# Group 3: what the map shows


def test_concepts_carry_their_ring_and_score(tmp_path):
    [yeast] = rank_them(tmp_path, {"yeast": 2}).concepts
    assert (yeast.ring.value, yeast.importance) == ("core", 0.7)
    assert len(yeast.definitions) == 2


def test_lines_to_an_idea_that_is_left_out_are_not_shown(tmp_path):
    result = rank_them(
        tmp_path,
        {"yeast": 100, "dough": 90, "crumb": 1},
        [link("yeast", "dough"), link("yeast", "dough", "b"), link("crumb", "dough")],
        shown_from=0.2,
        max_outer=0,
    )
    [connection] = result.connections
    assert (connection.from_concept, connection.to_concept) == ("yeast", "dough")
    assert len(connection.claims) == 2


def test_people_on_the_most_pages_come_first_and_have_their_own_limit(tmp_path):
    people = [person("Ana"), person("Ben", pages=3), person("Cleo")]
    result = rank_them(tmp_path, {"yeast": 1}, people=people, max_people=2)
    assert [item.name for item in result.people] == ["Ben", "Ana"]
    assert result.people_left_out == ["Cleo"]


# Group 4: saved and written down


def test_result_is_saved_and_every_placement_is_in_the_diary(tmp_path):
    result = rank_them(tmp_path, {"yeast": 100, "crumb": 1})
    saved = (tmp_path / "graph.json").read_text(encoding="utf-8")
    assert RankedMap.model_validate_json(saved) == result
    event = json.loads((tmp_path / "trace.jsonl").read_text())
    assert (event["step"], event["decided_by"], event["reason"]) == ("rank", "code", "map bread")
    assert event["inputs"]["settings"]["pages_weight"] == 0.7
    assert [item["name"] for item in event["outputs"]["placements"]] == ["yeast", "crumb"]


@pytest.mark.parametrize("people", [[], [person("Ana")]], ids=["nothing at all", "only people"])
def test_a_run_without_concepts_gives_an_empty_map(tmp_path, people):
    result = rank_them(tmp_path, {}, people=people)
    assert result.concepts == []
    assert len(result.people) == len(people)
