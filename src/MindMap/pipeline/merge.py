"""Pipeline: merge (section 05). Combines the verified pages into one set of concepts. No model.

Spec: docs/lectures/05-verify-and-merge/5-putting-it-together.md. Tests: tests/test_merge.py.
"""
from dataclasses import dataclass
from pathlib import Path

from MindMap.pipeline.verify import VerifiedPage
from MindMap.schema import Claim, Concept, Definition, Link, Person, Source, StrictModel
from MindMap.tools.extract import FoundConcept
from MindMap.trace import write_trace_event


class MergedFindings(StrictModel):
    """Everything the run found, with each concept and person listed once."""

    concepts: list[Concept]
    people: list[Person]
    links: list[Link]


@dataclass
class Card:
    """One concept as one page describes it."""

    found: FoundConcept
    source: Source


# All the cards that are about the same concept.
Group = list[Card]


def name_key(name: str) -> str:
    """Return the form in which names are compared: no capitals, hyphens or extra spaces."""
    return " ".join(name.casefold().replace("-", " ").split())


def main_names(group: Group) -> set[str]:
    return {name_key(card.found.name) for card in group}


def find_users_of_aliases(groups: list[Group]) -> dict[str, list[Group]]:
    """For each other name, list the groups that use it (not as their own main name)."""
    users: dict[str, list[Group]] = {}
    for group in groups:
        aliases = {name_key(other) for card in group for other in card.found.other_names}
        # Sorted, because the order of a set can differ from run to run.
        for alias in sorted(aliases - main_names(group)):
            users.setdefault(alias, []).append(group)
    return users


def find_pair_to_join(groups: list[Group]) -> tuple[Group, Group] | None:
    """Find a group whose main name is an other name of exactly one other group."""
    group_called = {name: group for group in groups for name in main_names(group)}
    for alias, users in find_users_of_aliases(groups).items():
        if alias in group_called and len(users) == 1:
            return users[0], group_called[alias]
    return None


def group_cards(cards: list[Card]) -> list[Group]:
    """Put the cards about the same concept together, by main name and stated other names."""
    by_name: dict[str, Group] = {}
    for card in cards:
        by_name.setdefault(name_key(card.found.name), []).append(card)
    groups = list(by_name.values())

    # Joining two groups can make another pair clear, so look again after each one.
    while (pair := find_pair_to_join(groups)) is not None:
        keep, absorb = pair
        keep.extend(absorb)
        groups.remove(absorb)
    return groups


def without_repeats(items: list) -> list:
    """Keep the first of each set of equal items, in order."""
    kept = []
    for item in items:
        if item not in kept:
            kept.append(item)
    return kept


def build_concept(group: Group) -> Concept:
    """Turn a group of cards into one concept that keeps every definition."""
    # Most trusted source first. Sorting keeps the page order among equals.
    cards = sorted(group, key=lambda card: card.source.trust_tier)

    # The name that most cards use. max returns the first of several equals, so the
    # most trusted source decides a tie.
    used = [name_key(card.found.name) for card in cards]
    name = max(cards, key=lambda card: used.count(name_key(card.found.name))).found.name

    other_names: dict[str, str] = {}
    for card in cards:
        for other in [card.found.name, *card.found.other_names]:
            if name_key(other) != name_key(name):
                other_names.setdefault(name_key(other), other)

    definitions = [
        Definition(
            text=card.found.definition,
            excerpt=card.found.excerpt,
            source_url=card.source.url,
            said_by=card.found.said_by,
            trust_tier=card.source.trust_tier,
        )
        for card in cards
    ]
    return Concept(
        name=name,
        other_names=list(other_names.values()),
        definitions=without_repeats(definitions),
    )


def merge_people(pages: list[VerifiedPage]) -> list[Person]:
    """List each person once, with every reason why they matter. Compares names only."""
    names: dict[str, str] = {}
    reasons: dict[str, list[Claim]] = {}
    for page in pages:
        for person in page.findings.people:
            key = name_key(person.name)
            names.setdefault(key, person.name)
            claim = Claim(
                statement=person.why_they_matter,
                source_url=page.source.url,
                excerpt=person.excerpt,
            )
            reasons.setdefault(key, []).append(claim)
    return [
        Person(name=names[key], why_they_matter=without_repeats(reasons[key])) for key in names
    ]


def names_that_lead_to(groups: list[Group], concepts: list[Concept]) -> dict[str, str]:
    """For each name that is clear, give the name of the concept it leads to.

    Main names always count. An other name counts only if a single concept uses it.
    """
    leads_to = {}
    for group, concept in zip(groups, concepts, strict=True):
        for name in main_names(group):
            leads_to[name] = concept.name
    for alias, users in find_users_of_aliases(groups).items():
        if len(users) == 1:
            leads_to[alias] = leads_to[name_key(users[0][0].found.name)]
    return leads_to


def merge_links(
    pages: list[VerifiedPage], leads_to: dict[str, str]
) -> tuple[list[Link], list[dict[str, str]]]:
    """Point the links at the merged concepts. Returns the links, and those left out.

    The same link from two pages stays twice, because each has its own proof.
    """
    links = []
    dropped = []
    for page in pages:
        for found in page.findings.links:
            from_concept = leads_to.get(name_key(found.from_concept))
            to_concept = leads_to.get(name_key(found.to_concept))
            if from_concept is None or to_concept is None:
                problem = "one of its ends does not lead to one clear concept"
            elif from_concept == to_concept:
                problem = "both ends are the same concept"
            else:
                problem = None

            if problem is not None:
                ends = f"{found.from_concept} -> {found.to_concept}"
                dropped.append({"link": ends, "source_url": page.source.url, "problem": problem})
                continue
            claim = Claim(
                statement=found.statement, source_url=page.source.url, excerpt=found.excerpt
            )
            links.append(
                Link(
                    from_concept=from_concept,
                    to_concept=to_concept,
                    link_type=found.link_type,
                    claim=claim,
                )
            )
    return without_repeats(links), dropped


def merge(pages: list[VerifiedPage], run_dir: Path, *, reason: str) -> MergedFindings:
    """Combine the verified pages into one entry per concept and person; save and trace it.

    Keeps every definition and never sets `contested`. Drops a link if an end does not
    lead to one clear concept, or if both ends are the same concept.
    """
    # 1. Concepts: group the cards of all pages, then build one concept from each group.
    cards = [Card(found, page.source) for page in pages for found in page.findings.concepts]
    groups = group_cards(cards)
    concepts = [build_concept(group) for group in groups]

    # 2. People and links.
    people = merge_people(pages)
    links, dropped_links = merge_links(pages, names_that_lead_to(groups, concepts))

    # 3. Save, then trace. The diary says which names were joined, and what was left out.
    result = MergedFindings(concepts=concepts, people=people, links=links)
    merged_file = "merged.json"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / merged_file).write_text(result.model_dump_json(indent=2), encoding="utf-8")
    joined_names = [sorted(main_names(group)) for group in groups if len(main_names(group)) > 1]
    unclear_names = [
        alias for alias, users in find_users_of_aliases(groups).items() if len(users) > 1
    ]
    write_trace_event(
        run_dir,
        step="merge",
        decided_by="code",
        decision="combined the pages",
        reason=reason,
        inputs={"clean_files": [page.clean_file for page in pages]},
        outputs={
            "merged_file": merged_file,
            "concepts": len(concepts),
            "people": len(people),
            "links": len(links),
            "joined_names": joined_names,
            "unclear_names": unclear_names,
            "dropped_links": dropped_links,
        },
    )
    return result
