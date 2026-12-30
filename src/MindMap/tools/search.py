"""Tool: search (section 03). Asks Wikipedia which pages match some words.

Spec: docs/lectures/03-getting-pages/0-overview.md, section 7. Tests: tests/test_web.py, group 6.
"""
import hashlib
import html
import json
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx
from pydantic import BaseModel

from MindMap.tools.web import polite_get
from MindMap.trace import write_trace_event

WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
WIKIPEDIA_PAGE = "https://en.wikipedia.org/wiki/"


class SearchResult(BaseModel):
    """One page that might be worth fetching."""

    title: str
    url: str
    snippet: str


def make_result(item: dict[str, Any]) -> SearchResult:
    """Turn one item from Wikipedia's reply into a SearchResult."""
    without_tags = re.sub(r"<[^>]+>", "", item["snippet"])
    return SearchResult(
        title=item["title"],
        url=WIKIPEDIA_PAGE + quote(item["title"].replace(" ", "_")),
        snippet=html.unescape(without_tags),
    )


def search(
    query: str,
    run_dir: Path,
    *,
    client: httpx.Client,
    reason: str,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
    max_results: int = 10,
) -> list[SearchResult]:
    """Ask Wikipedia's search which pages match `query`; save the reply and trace it.

    An empty list means nothing matched. An error reply raises RuntimeError.
    """

    def trace(decision: str, outputs: dict[str, Any]) -> None:
        write_trace_event(
            run_dir,
            step="search",
            decided_by="code",
            decision=decision,
            reason=reason,
            inputs={"query": query, "max_results": max_results},
            outputs=outputs,
        )

    # 1. Look for a saved reply. The fingerprint covers everything we would send.
    params: dict[str, str | int] = {
        "action": "query",
        "list": "search",
        "format": "json",
        "srsearch": query,
        "srlimit": max_results,
    }
    fingerprint = hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()
    saved_file = run_dir / "search" / f"{fingerprint}.json"

    replayed = saved_file.exists()
    if replayed:
        reply = json.loads(saved_file.read_text(encoding="utf-8"))["response"]
    else:
        # 2. Ask politely.
        response = polite_get(
            client, WIKIPEDIA_API, params=params, wait_seconds=wait_seconds, sleep=sleep
        )

        # 3. Check it. Wikipedia can report an error inside a reply with status 200.
        if response.status_code != 200:
            trace("search failed", {"status": response.status_code})
            raise RuntimeError(f"Search got status {response.status_code} for {query!r}")
        reply = response.json()
        if "error" in reply:
            trace("search failed", {"error": reply["error"]})
            raise RuntimeError(f"Search error for {query!r}: {reply['error']}")

        # 4. Save it, only now that we know it is a real answer.
        saved_file.parent.mkdir(parents=True, exist_ok=True)
        saved_file.write_text(
            json.dumps({"request": params, "response": reply}, indent=2), encoding="utf-8"
        )

    # 5. Make the results. An empty list is a real answer: nothing matched.
    results = [make_result(item) for item in reply["query"]["search"]]
    trace(
        "used the saved search" if replayed else "searched",
        {"urls": [result.url for result in results]},
    )
    return results
