"""Pipeline: rank (section 06). Scores the concepts and puts them in rings. No model.

Spec: docs/lectures/06-graph-and-rings/4-putting-it-together.md. Tests: tests/test_rank.py.
"""
from pathlib import Path

import networkx as nx

from MindMap.config import MapSettings
from MindMap.pipeline.graph import build_graph, count_neighbours
from MindMap.pipeline.merge import MergedFindings
from MindMap.schema import Claim, Concept, LinkType, Person, Ring, StrictModel
from MindMap.trace import write_trace_event


class Placement(StrictModel):
    """Why a concept is where it is: what was counted, the score, and the reason."""

    name: str
    pages: int
    neighbours: int
    importance: float
    ring: Ring | None  # None: left out of the map
    why: str


class Connection(StrictModel):
    """One line on the map, with every page that supports it."""

    from_concept: str
    to_concept: str
    link_type: LinkType
    claims: list[Claim]


class RankedMap(StrictModel):
    """What the map shows, and a placement for every concept, also those left out."""

    concepts: list[Concept]
    people: list[Person]
    connections: list[Connection]
    placements: list[Placement]
    people_left_out: list[str]


def count_pages(concept: Concept) -> int:
    """Count the different pages that define this concept."""
    return len({definition.source_url for definition in concept.definitions})


def score_concepts(graph: nx.MultiDiGraph, pages_weight: float) -> list[Placement]:
    """Score every concept from 0 to 1, the most important first. Rings come later."""
    counts = {
        name: (count_pages(concept), count_neighbours(graph, name))
        for name, concept in graph.nodes(data="concept")
    }
    # Each count is compared with the highest one. "or 1" avoids dividing by zero.
    most_pages = max((pages for pages, _ in counts.values()), default=0) or 1
    most_neighbours = max((neighbours for _, neighbours in counts.values()), default=0) or 1

    placements = []
    for name, (pages, neighbours) in counts.items():
        score = pages_weight * pages / most_pages
        score += (1 - pages_weight) * neighbours / most_neighbours
        placements.append(
            Placement(
                name=name,
                pages=pages,
                neighbours=neighbours,
                importance=round(score, 3),
                ring=None,
                why="",
            )
        )
    # Equal scores: more pages first, then by name, so that the order never changes.
    return sorted(
        placements, key=lambda item: (-item.importance, -item.pages, item.name.casefold())
    )


def place_in_rings(scored: list[Placement], settings: MapSettings) -> list[Placement]:
    """Give each concept a ring by its score. What doesn't fit moves one ring outward."""
    rings = [
        (Ring.CORE, settings.core_from, settings.max_core),
        (Ring.INNER, settings.inner_from, settings.max_inner),
        (Ring.OUTER, settings.shown_from, settings.max_outer),
    ]
    used = {ring: 0 for ring, _, _ in rings}
    placed = []
    for item in scored:
        if item.importance < settings.shown_from:
            placed.append(item.model_copy(update={"why": "left out: the score is too low"}))
            continue

        full = []
        for ring, lowest_score, largest_size in rings:
            if item.importance < lowest_score:
                continue
            if used[ring] < largest_size:
                used[ring] += 1
                why = f"moved outward: {' and '.join(full)} full" if full else "by its score"
                placed.append(item.model_copy(update={"ring": ring, "why": why}))
                break
            full.append(ring.value)
        else:
            placed.append(item.model_copy(update={"why": "left out: every ring is full"}))
    return placed


def rank(
    merged: MergedFindings, run_dir: Path, *, settings: MapSettings, reason: str
) -> RankedMap:
    """Decide what the map shows and where; save it as graph.json and trace it."""
    # 1. Build the graph, score every concept and choose the rings.
    graph = build_graph(merged.concepts, merged.links)
    placements = place_in_rings(score_concepts(graph, settings.pages_weight), settings)

    # 2. Keep the concepts that have a ring, the most important first.
    concepts = [
        graph.nodes[item.name]["concept"].model_copy(
            update={"ring": item.ring, "importance": item.importance}
        )
        for item in placements
        if item.ring is not None
    ]

    # 3. Keep the connections whose two ends are both on the map.
    shown = {concept.name for concept in concepts}
    connections = [
        Connection(from_concept=start, to_concept=end, link_type=kind, claims=claims)
        for start, end, kind, claims in graph.edges(keys=True, data="claims")
        if start in shown and end in shown
    ]

    # 4. People: those on the most pages first. Sorting keeps the order among equals.
    people = sorted(
        merged.people,
        key=lambda person: len({claim.source_url for claim in person.why_they_matter}),
        reverse=True,
    )

    # 5. Save, then trace. Every placement goes in the diary, with its reason.
    result = RankedMap(
        concepts=concepts,
        people=people[: settings.max_people],
        connections=connections,
        placements=placements,
        people_left_out=[person.name for person in people[settings.max_people :]],
    )
    graph_file = "graph.json"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / graph_file).write_text(result.model_dump_json(indent=2), encoding="utf-8")
    write_trace_event(
        run_dir,
        step="rank",
        decided_by="code",
        decision="scored the concepts and chose the rings",
        reason=reason,
        inputs={"concepts": len(merged.concepts), "settings": settings.model_dump()},
        outputs={
            "graph_file": graph_file,
            "concepts": len(result.concepts),
            "people": len(result.people),
            "connections": len(result.connections),
            "placements": [item.model_dump(mode="json") for item in placements],
            "people_left_out": result.people_left_out,
        },
    )
    return result
