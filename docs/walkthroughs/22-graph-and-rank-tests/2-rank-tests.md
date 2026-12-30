# Part 2: The tests for the ranking

*Walkthrough 22 · [Overview](0-overview.md) · Previous: [Part 1](1-graph-tests.md)*

## What they share

```python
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
```

The settings are written down here, and not read from your settings file. Otherwise a test would fail whenever you try out another limit.

```python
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
```

`concept("yeast", 3)` makes an idea that's defined on three pages. `rank_them` takes a dictionary such as `{"yeast": 10}`, and runs the real `rank`. `**changes` lets a test change one setting. `scores` and `rings` pick out what a test wants to look at.

`item.ring and item.ring.value` gives the name of the ring, or `None` if there isn't one.

## Group 1: the score

```python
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
```

**What could go wrong:** the formula is wrong, and every map is a little off. Nobody would notice by looking.

The sums are in the comments, so you can check them. **If it fails,** you see both versions. Here the weights were swapped:

```text
AssertionError: assert {'yeast': 0.4... 'salt': 0.21} == {'yeast': 0.8... 'salt': 0.29}
```

```python
def test_weight_comes_from_the_settings(tmp_path):
    result = rank_them(
        tmp_path, {"yeast": 4, "dough": 1, "salt": 1}, [link("dough", "salt")], pages_weight=0.0
    )
    assert scores(result) == {"dough": 1.0, "salt": 1.0, "yeast": 0.0}
```

With a weight of 0 for pages, only links count. Yeast is on the most pages, and gets nothing. So the setting is really used.

```python
def test_two_definitions_from_one_page_count_as_one_page(tmp_path):
    twice = concept("yeast", 1)
    twice.definitions.append(twice.definitions[0].model_copy(update={"text": "In other words."}))
    merged = MergedFindings(concepts=[twice], people=[], links=[])
    result = rank(merged, tmp_path, settings=SETTINGS, reason="map bread")
    assert result.placements[0].pages == 1
```

One long page that explains yeast twice is still one page.

```python
def test_without_any_links_only_pages_count(tmp_path):
    assert scores(rank_them(tmp_path, {"yeast": 4, "salt": 2})) == {"yeast": 0.7, "salt": 0.35}
```

If nobody found any links, everything must still work. **If it fails:** `ZeroDivisionError`.

```python
def test_equal_scores_are_ordered_by_name(tmp_path):
    result = rank_them(tmp_path, {"Yeast": 1, "dough": 1, "salt": 1})
    assert [item.name for item in result.placements] == ["dough", "salt", "Yeast"]
```

Three equal ideas must always come in the same order. One has a capital letter, to check that it doesn't jump the queue.

```python
def test_with_equal_scores_more_pages_come_first(tmp_path):
    links = [link("dough", "yeast"), link("dough", "salt")]
    result = rank_them(tmp_path, {"dough": 1, "salt": 1, "yeast": 2}, links, pages_weight=0.5)
    assert [(item.name, item.importance) for item in result.placements] == [
        ("yeast", 0.75),  # 0.5 * 2/2 + 0.5 * 1/2
        ("dough", 0.75),  # 0.5 * 1/2 + 0.5 * 2/2
        ("salt", 0.5),
    ]
```

Yeast and dough both get 0.75, in different ways: yeast has more pages, and dough more neighbours. Yeast must be first, although dough comes earlier in the alphabet. My first version of the tests didn't check this.

```python
def test_an_idea_without_any_definition_scores_zero(tmp_path):
    assert scores(rank_them(tmp_path, {"yeast": 0})) == {"yeast": 0.0}
```

`merge` never makes an idea without a definition. But the schema allows it, so it mustn't cause a crash.

## Group 2: the rings

```python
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
```

Limits are where mistakes like to hide. So for each limit, there's one idea just above it and one just below. The scores are in the comments.

```python
def test_a_score_exactly_on_the_limit_is_in(tmp_path):
    result = rank_them(tmp_path, {"a": 10, "b": 5}, core_from=0.7, inner_from=0.35)
    assert rings(result) == {"a": "core", "b": "inner"}
```

And what about exactly *on* the limit? "0.6 or more" means that it's in. **If it fails,** somebody wrote `<=` where `<` should be, and everything moves one ring out.

```python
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
```

Five ideas that all have a score for the core, and tiny rings. This checks the whole chain: into the core, moved once, moved twice, left out. It also checks the reasons, word for word. They're what you'll read when you wonder about a map.

```python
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
```

The crumb isn't on the map. But its placement is there, with all the numbers and the reason.

## Group 3: what the map shows

```python
# Group 3: what the map shows


def test_concepts_carry_their_ring_and_score(tmp_path):
    [yeast] = rank_them(tmp_path, {"yeast": 2}).concepts
    assert (yeast.ring.value, yeast.importance) == ("core", 0.7)
    assert len(yeast.definitions) == 2
```

The ideas on the map have their ring and score filled in, and still have all their definitions.

```python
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
```

The crumb is left out, so the line from crumb to dough must go too. The line from yeast to dough stays, with both proofs.

```python
def test_people_on_the_most_pages_come_first_and_have_their_own_limit(tmp_path):
    people = [person("Ana"), person("Ben", pages=3), person("Cleo")]
    result = rank_them(tmp_path, {"yeast": 1}, people=people, max_people=2)
    assert [item.name for item in result.people] == ["Ben", "Ana"]
    assert result.people_left_out == ["Cleo"]
```

Ben is on three pages, so he comes first. There's room for two, so Cleo is left out, and is named as left out.

## Group 4: saved and written down

```python
# Group 4: saved and written down


def test_result_is_saved_and_every_placement_is_in_the_diary(tmp_path):
    result = rank_them(tmp_path, {"yeast": 100, "crumb": 1})
    saved = (tmp_path / "graph.json").read_text(encoding="utf-8")
    assert RankedMap.model_validate_json(saved) == result
    event = json.loads((tmp_path / "trace.jsonl").read_text())
    assert (event["step"], event["decided_by"], event["reason"]) == ("rank", "code", "map bread")
    assert event["inputs"]["settings"]["pages_weight"] == 0.7
    assert [item["name"] for item in event["outputs"]["placements"]] == ["yeast", "crumb"]
```

The file holds exactly the result. The diary has the settings that were used and *both* ideas, also the one that isn't on the map.

```python
@pytest.mark.parametrize("people", [[], [person("Ana")]], ids=["nothing at all", "only people"])
def test_a_run_without_concepts_gives_an_empty_map(tmp_path, people):
    result = rank_them(tmp_path, {}, people=people)
    assert result.concepts == []
    assert len(result.people) == len(people)
```

A run can end without any ideas, for example if the budget is used up at once. Then the map is empty, and nothing crashes. It runs once with nothing at all, and once with only a person.

## Where this leaves us

If all of these are green, the score is the sum that you chose, the limits are exact, the rings never get too full, and every idea has a reason for its place.

Would you like to see one fail? In `rank.py`, change `if item.importance < lowest_score:` to `<=`, run the tests, and read the message. Then change it back.
