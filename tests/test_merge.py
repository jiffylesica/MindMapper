"""Acceptance tests for section 05, second half: merge. No model, no network."""
import json
from itertools import permutations

import pytest

from MindMap.pipeline.merge import MergedFindings, merge
from MindMap.pipeline.verify import VerifiedPage
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import PageFindings


def concept(name, other_names=(), definition="What it is.", said_by=None):
    return {
        "excerpt": f"a sentence about {name}",
        "definition": definition,
        "name": name,
        "other_names": list(other_names),
        "said_by": said_by,
    }


def person(name, why="Wrote about bread."):
    return {"excerpt": f"a sentence about {name}", "why_they_matter": why, "name": name}


def link(start, finish, link_type="is_part_of"):
    return {
        "excerpt": f"a sentence about {start} and {finish}",
        "statement": f"{start} belongs to {finish}.",
        "from_concept": start,
        "to_concept": finish,
        "link_type": link_type,
    }


def page(site, concepts=(), people=(), links=(), trust_tier=5):
    return VerifiedPage(
        source=Source(
            title=site,
            url=f"https://{site}.example/",
            trust_tier=trust_tier,
            source_type=SourceType.ARTICLE,
        ),
        clean_file=f"clean/{site}.txt",
        findings=PageFindings.model_validate(
            {"concepts": list(concepts), "people": list(people), "links": list(links)}
        ),
        rejected=[],
    )


def combine(run_dir, *pages):
    return merge(list(pages), run_dir, reason="learn about bread")


def names(result):
    return [item.name for item in result.concepts]


def last_event(run_dir):
    return json.loads((run_dir / "trace.jsonl").read_text().splitlines()[-1])


# Group 1: which cards are about the same concept?


@pytest.mark.parametrize("name", ["Sourdough Starter", "sourdough-starter", " sourdough  starter"])
def test_small_differences_in_a_name_do_not_matter(tmp_path, name):
    result = combine(
        tmp_path, page("a", [concept("sourdough starter")]), page("b", [concept(name)])
    )
    assert names(result) == ["sourdough starter"]


def test_different_names_stay_apart(tmp_path):
    result = combine(tmp_path, page("a", [concept("yeast")]), page("b", [concept("wild yeast")]))
    assert names(result) == ["yeast", "wild yeast"]


@pytest.mark.parametrize("order", [1, -1], ids=["alias first", "alias last"])
def test_stated_other_name_joins_two_concepts(tmp_path, order):
    pages = [page("a", [concept("sourdough starter", ["levain"])]), page("b", [concept("levain")])]
    result = combine(tmp_path, *pages[::order])
    assert len(result.concepts) == 1
    assert last_event(tmp_path)["outputs"]["joined_names"] == [["levain", "sourdough starter"]]


def test_a_chain_of_other_names_is_joined(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["levain"])]),
        page("b", [concept("levain", ["leaven"])]),
        page("c", [concept("leaven")]),
    )
    assert len(result.concepts) == 1


def test_other_name_that_fits_two_concepts_joins_nothing(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["mother"])]),
        page("b", [concept("vinegar culture", ["mother"])]),
        page("c", [concept("mother")]),
    )
    assert names(result) == ["sourdough starter", "vinegar culture", "mother"]
    assert last_event(tmp_path)["outputs"]["unclear_names"] == ["mother"]


def test_two_concepts_that_only_share_an_other_name_stay_apart(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["mother"])]),
        page("b", [concept("vinegar culture", ["mother"])]),
    )
    assert names(result) == ["sourdough starter", "vinegar culture"]


def test_other_name_can_become_clear_after_joining(tmp_path):
    # "leaven" seems to fit two concepts, until those two turn out to be one.
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["levain", "leaven"])]),
        page("b", [concept("levain", ["leaven"])]),
        page("c", [concept("leaven")]),
    )
    assert len(result.concepts) == 1


def test_order_of_the_pages_does_not_change_what_is_joined(tmp_path):
    pages = [
        page("a", [concept("sourdough starter", ["levain", "mother"])]),
        page("b", [concept("levain")]),
        page("c", [concept("vinegar culture", ["mother"])]),
        page("d", [concept("mother")]),
    ]
    for number, order in enumerate(permutations(pages)):
        run_dir = tmp_path / str(number)
        combine(run_dir, *order)
        joined = last_event(run_dir)["outputs"]["joined_names"]
        assert joined == [["levain", "sourdough starter"]]


# Group 2: what a joined concept looks like


def test_every_definition_is_kept_with_its_proof(tmp_path):
    result = combine(
        tmp_path,
        page("blog", [concept("levain", definition="Fermented flour paste.")], trust_tier=5),
        page(
            "school",
            [concept("levain", definition="A living culture.", said_by="Ana Brook")],
            trust_tier=3,
        ),
    )
    [levain] = result.concepts
    assert [item.model_dump() for item in levain.definitions] == [
        {
            "text": "A living culture.",
            "excerpt": "a sentence about levain",
            "source_url": "https://school.example/",
            "said_by": "Ana Brook",
            "said_on": None,
            "trust_tier": 3,
        },
        {
            "text": "Fermented flour paste.",
            "excerpt": "a sentence about levain",
            "source_url": "https://blog.example/",
            "said_by": None,
            "said_on": None,
            "trust_tier": 5,
        },
    ]


def test_the_most_used_name_wins(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("levain", ["sourdough starter"])], trust_tier=1),
        page("b", [concept("sourdough starter", ["mother"])]),
        page("c", [concept("Sourdough starter")]),
    )
    assert names(result) == ["sourdough starter"]
    assert result.concepts[0].other_names == ["levain", "mother"]


def test_the_most_trusted_source_decides_a_tie(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("levain", ["sourdough starter"])], trust_tier=5),
        page("b", [concept("sourdough starter")], trust_tier=2),
    )
    assert names(result) == ["sourdough starter"]


def test_nothing_is_called_contested_or_ranked_yet(tmp_path):
    [levain] = combine(
        tmp_path,
        page("a", [concept("levain", definition="A paste.")]),
        page("b", [concept("levain", definition="A gas.")]),
    ).concepts
    assert levain.contested is False
    assert levain.ring is None


def test_the_same_page_twice_changes_nothing(tmp_path):
    one = page(
        "a",
        [concept("levain"), concept("dough")],
        [person("Ana Brook")],
        [link("levain", "dough")],
    )
    assert combine(tmp_path / "twice", one, one) == combine(tmp_path / "once", one)


# Group 3: people and links


def test_a_person_is_listed_once_with_every_reason(tmp_path):
    result = combine(
        tmp_path,
        page("a", people=[person("Ana Brook", "Wrote about starters.")]),
        page("b", people=[person("ana brook", "Ran a bakery."), person("A. Brook")]),
    )
    assert [item.name for item in result.people] == ["Ana Brook", "A. Brook"]
    reasons = result.people[0].why_they_matter
    assert [(reason.statement, reason.source_url) for reason in reasons] == [
        ("Wrote about starters.", "https://a.example/"),
        ("Ran a bakery.", "https://b.example/"),
    ]


def test_links_follow_the_joined_concepts(tmp_path):
    result = combine(
        tmp_path,
        page("a", [concept("sourdough starter", ["levain", "chef"]), concept("wild yeast")]),
        page("b", [concept("levain")], links=[link("Wild yeast", "levain")]),
        page("c", links=[link("wild yeast", "chef")]),
    )
    ends = [(item.from_concept, item.to_concept, item.claim.source_url) for item in result.links]
    assert ends == [
        ("wild yeast", "sourdough starter", "https://b.example/"),
        ("wild yeast", "sourdough starter", "https://c.example/"),
    ]


@pytest.mark.parametrize(
    ("finish", "problem"),
    [
        ("oven", "one of its ends does not lead to one clear concept"),
        ("mother", "one of its ends does not lead to one clear concept"),
        ("levain", "both ends are the same concept"),
    ],
    ids=["unknown", "unclear", "itself"],
)
def test_links_that_lead_nowhere_are_dropped_and_traced(tmp_path, finish, problem):
    result = combine(
        tmp_path,
        page(
            "a",
            [
                concept("sourdough starter", ["levain", "mother"]),
                concept("vinegar culture", ["mother"]),
            ],
            links=[link("sourdough starter", finish)],
        ),
    )
    assert result.links == []
    assert last_event(tmp_path)["outputs"]["dropped_links"] == [
        {
            "link": f"sourdough starter -> {finish}",
            "source_url": "https://a.example/",
            "problem": problem,
        }
    ]


# Group 4: saved and written down


def test_result_is_saved_and_traced(tmp_path):
    result = combine(tmp_path, page("a", [concept("levain")], [person("Ana Brook")]))
    saved = (tmp_path / "merged.json").read_text(encoding="utf-8")
    assert MergedFindings.model_validate_json(saved) == result
    event = last_event(tmp_path)
    assert (event["step"], event["decided_by"]) == ("merge", "code")
    assert event["reason"] == "learn about bread"
    assert event["inputs"] == {"clean_files": ["clean/a.txt"]}
    counts = {key: event["outputs"][key] for key in ("concepts", "people", "links")}
    assert counts == {"concepts": 1, "people": 1, "links": 0}


def test_no_pages_give_an_empty_result(tmp_path):
    assert combine(tmp_path) == MergedFindings(concepts=[], people=[], links=[])
