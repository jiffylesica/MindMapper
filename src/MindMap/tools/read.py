"""Tool: read (section 03). Turns a saved page into clean text that carries its source.

Spec: docs/lectures/03-getting-pages/0-overview.md, section 7. Tests: tests/test_web.py, group 5.
"""
from pathlib import Path
from typing import Any

import trafilatura
from pydantic import BaseModel

from MindMap.schema import Source, SourceType
from MindMap.tools.fetch import FetchedPage
from MindMap.trace import write_trace_event

# Wikipedia's list of footnotes. It explains nothing, and it can be a third of a long page.
REFERENCE_LISTS = "//ol[contains(@class, 'references')]"


class CleanPage(BaseModel):
    """The readable text of one page, together with its source."""

    source: Source
    text: str
    clean_file: str  # relative to the run folder, such as "clean/3f2a....txt"


def read(
    page: FetchedPage,
    run_dir: Path,
    *,
    trust_tier: int,
    source_type: SourceType,
    reason: str,
) -> CleanPage:
    """Turn a saved page into clean text plus its source. Never uses the network.

    Raises RuntimeError if no readable text is found.
    """

    def trace(decision: str, outputs: dict[str, Any]) -> None:
        write_trace_event(
            run_dir,
            step="read",
            decided_by="code",
            decision=decision,
            reason=reason,
            inputs={"raw_file": page.raw_file},
            outputs=outputs,
        )

    # 1. Open the saved page and keep only the main text.
    raw = (run_dir / page.raw_file).read_bytes()
    text = trafilatura.extract(
        raw, url=page.url, include_comments=False, prune_xpath=REFERENCE_LISTS
    )
    if not text:
        trace("found no readable text", {})
        raise RuntimeError(f"No readable text in {page.raw_file} from {page.url}")

    # 2. Build the source. The title and date are found in the page; the date is only a hint.
    details = trafilatura.extract_metadata(raw, default_url=page.url)
    source = Source(
        title=details.title or page.url,
        url=page.url,
        date=details.date,
        trust_tier=trust_tier,
        source_type=source_type,
    )

    # 3. Save the text under the same fingerprint as the page, then trace it.
    clean_file = f"clean/{Path(page.raw_file).stem}.txt"
    (run_dir / clean_file).parent.mkdir(parents=True, exist_ok=True)
    (run_dir / clean_file).write_text(text, encoding="utf-8")
    trace("cleaned the page", {"clean_file": clean_file, "characters": len(text)})
    return CleanPage(source=source, text=text, clean_file=clean_file)
