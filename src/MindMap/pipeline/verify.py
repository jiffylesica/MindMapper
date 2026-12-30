"""Pipeline: verify (section 05). Keeps only what the saved page really says. No model.

Spec: docs/lectures/05-verify-and-merge/5-putting-it-together.md. Tests: tests/test_verify.py.
"""
import re
from pathlib import Path
from typing import Literal

from MindMap.schema import Source, StrictModel
from MindMap.tools.extract import Extraction, PageFindings
from MindMap.trace import write_trace_event

# A shorter quote, such as "the dough", is on almost every page and proves nothing.
MIN_EXCERPT_WORDS = 3

# Cuts a text into pieces. The order matters: the first line that fits wins.
PIECE = re.compile(
    r"""
    (?P<footnote> \[ (?: \d+ | [a-z] ) \] )   # a footnote mark: [1] or [a]
    | \d+ (?: [.,] \d+ )+                     # a number such as 3.5 stays in one piece
    | \w+ (?: ['’‑–-] \w+ )*                  # so does a word such as can't or well-known
    | [^\w\s]                                 # any other sign, by itself
    """,
    re.VERBOSE,
)

# Curly and straight quote marks, and long and short dashes, count as the same sign.
SAME_SIGNS = str.maketrans("‘’“”‑–—", "''\"\"---")


class Rejected(StrictModel):
    """Something the model wrote that the page does not support, and what was wrong."""

    kind: Literal["concept", "person", "link", "other_name", "said_by"]
    name: str
    text: str  # what we looked for on the page
    problem: str


class VerifiedPage(StrictModel):
    """The findings of one page that passed the check, and a record of what did not."""

    source: Source
    clean_file: str
    findings: PageFindings
    rejected: list[Rejected]


def split_into_pieces(text: str) -> list[tuple[str, int, int]]:
    """Cut a text into (piece, start, end). Leaves out spaces and footnote marks."""
    return [
        (match.group().translate(SAME_SIGNS).casefold(), match.start(), match.end())
        for match in PIECE.finditer(text)
        if not match["footnote"]
    ]


def find_on_page(wanted: str, page_text: str) -> str | None:
    """Return the page's own words for `wanted`, or None if they are not there.

    Forgives capitals, spacing, footnote marks and the style of quote marks and dashes.
    Every word and every other sign must match, in the same order.
    """
    wanted_pieces = [piece for piece, _, _ in split_into_pieces(wanted)]
    page = split_into_pieces(page_text)
    page_pieces = [piece for piece, _, _ in page]
    length = len(wanted_pieces)
    if length == 0:
        return None

    for first in range(len(page_pieces) - length + 1):
        if page_pieces[first : first + length] == wanted_pieces:
            start = page[first][1]
            end = page[first + length - 1][2]
            return page_text[start:end]
    return None


def other_name_is_on_page(name: str, page_text: str) -> bool:
    """Say whether the page uses `name` or its regular plural, such as "ANNs" for "ANN"."""
    forms = [name, name + "s", name + "es"]
    if name.endswith("y"):
        forms.append(name[:-1] + "ies")
    return any(find_on_page(form, page_text) is not None for form in forms)


def verify(extraction: Extraction, run_dir: Path, *, reason: str) -> VerifiedPage:
    """Check one page's findings against its saved text; save and trace the result.

    Drops an item whose excerpt is not on the page. Each excerpt that passes is replaced
    by the page's own words.
    """
    page_text = (run_dir / extraction.clean_file).read_text(encoding="utf-8")
    rejected: list[Rejected] = []

    def reject(kind: str, name: str, text: str, problem: str) -> None:
        rejected.append(Rejected(kind=kind, name=name, text=text, problem=problem))

    def check_excerpt(kind: str, name: str, excerpt: str) -> str | None:
        words = [piece for piece, _, _ in split_into_pieces(excerpt) if piece[0].isalnum()]
        if len(words) < MIN_EXCERPT_WORDS:
            reject(kind, name, excerpt, "the quote is too short to prove anything")
            return None
        found = find_on_page(excerpt, page_text)
        if found is None:
            reject(kind, name, excerpt, "the quote is not on the page")
        return found

    # 1. Concepts. Other names and the speaker must be on the page too, but a wrong one
    # only costs that detail, not the whole concept.
    concepts = []
    for concept in extraction.findings.concepts:
        excerpt = check_excerpt("concept", concept.name, concept.excerpt)
        if excerpt is None:
            continue
        other_names = []
        for other_name in concept.other_names:
            if other_name_is_on_page(other_name, page_text):
                other_names.append(other_name)
            else:
                reject("other_name", concept.name, other_name, "this name is not on the page")
        said_by = concept.said_by
        if said_by is not None and find_on_page(said_by, page_text) is None:
            reject("said_by", concept.name, said_by, "this name is not on the page")
            said_by = None
        checked = {"excerpt": excerpt, "other_names": other_names, "said_by": said_by}
        concepts.append(concept.model_copy(update=checked))

    # 2. People. Without the right name there is nobody to show, so the name must be there.
    people = []
    for person in extraction.findings.people:
        excerpt = check_excerpt("person", person.name, person.excerpt)
        if excerpt is None:
            continue
        if find_on_page(person.name, page_text) is None:
            reject("person", person.name, person.name, "this name is not on the page")
            continue
        people.append(person.model_copy(update={"excerpt": excerpt}))

    # 3. Links. Whether both ends exist is for merge: another page may define them.
    links = []
    for link in extraction.findings.links:
        name = f"{link.from_concept} -> {link.to_concept}"
        excerpt = check_excerpt("link", name, link.excerpt)
        if excerpt is not None:
            links.append(link.model_copy(update={"excerpt": excerpt}))

    # 4. Save, then trace. What was rejected goes in the diary in full.
    result = VerifiedPage(
        source=extraction.source,
        clean_file=extraction.clean_file,
        findings=PageFindings(concepts=concepts, people=people, links=links),
        rejected=rejected,
    )
    verified_file = f"verified/{Path(extraction.clean_file).stem}.json"
    (run_dir / verified_file).parent.mkdir(parents=True, exist_ok=True)
    (run_dir / verified_file).write_text(result.model_dump_json(indent=2), encoding="utf-8")
    write_trace_event(
        run_dir,
        step="verify",
        decided_by="code",
        decision="checked the findings against the page",
        reason=reason,
        inputs={"clean_file": extraction.clean_file},
        outputs={
            "verified_file": verified_file,
            "concepts": len(concepts),
            "people": len(people),
            "links": len(links),
            "rejected": [item.model_dump() for item in rejected],
        },
    )
    return result
