"""Tool: fetch (section 03). Downloads one page, politely, and saves it as it arrived.

Spec: docs/lectures/03-getting-pages/0-overview.md, section 7. Tests: tests/test_web.py, groups 2 to 4 and 7.
"""
import datetime
import hashlib
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from pydantic import BaseModel

from MindMap.tools.web import polite_get
from MindMap.trace import write_trace_event


class FetchedPage(BaseModel):
    """The label for one saved page: where it came from, when, and where the copy is."""

    url: str
    fetched_at: datetime.datetime
    raw_file: str  # relative to the run folder, such as "raw/3f2a....html"


def allowed_by_robots(
    url: str,
    run_dir: Path,
    *,
    client: httpx.Client,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
) -> bool:
    """Say whether the site's robots.txt lets us fetch `url`. Asks each site once per run."""
    parts = urlsplit(url)
    saved_rules = run_dir / "robots" / f"{parts.netloc}.txt"

    if not saved_rules.exists():
        robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
        reply = polite_get(client, robots_url, wait_seconds=wait_seconds, sleep=sleep)
        if reply.status_code == 200:
            rules = reply.text
        elif 400 <= reply.status_code < 500 and reply.status_code != 429:
            rules = ""  # the site has no robots.txt, so it has no rules
        else:
            return False  # there may be rules we can't see, so stay away
        saved_rules.parent.mkdir(parents=True, exist_ok=True)
        saved_rules.write_text(rules, encoding="utf-8")

    parser = RobotFileParser()
    parser.parse(saved_rules.read_text(encoding="utf-8").splitlines())
    return parser.can_fetch(client.headers["User-Agent"], url)


def fetch(
    url: str,
    run_dir: Path,
    *,
    client: httpx.Client,
    allowed_domains: list[str],
    reason: str,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
) -> FetchedPage:
    """Download one page, save it exactly as it arrived, label it and trace it.

    Refuses (RuntimeError) a site that is not in `allowed_domains`, a page robots.txt
    closes to us, and any reply other than 200.
    """

    def trace(decision: str, outputs: dict[str, Any]) -> None:
        write_trace_event(
            run_dir,
            step="fetch",
            decided_by="code",
            decision=decision,
            reason=reason,
            inputs={"url": url},
            outputs=outputs,
        )

    # 1. Only visit sites on the list. Compare the whole site name, not a piece of the address.
    if urlsplit(url).hostname not in allowed_domains:
        trace("refused: the site is not on the list", {})
        raise RuntimeError(f"Site not in allowed_domains: {url}")

    # 2. Look for a saved copy. The label is saved last, so it proves the page is complete.
    fingerprint = hashlib.sha256(url.encode()).hexdigest()
    label_file = run_dir / "raw" / f"{fingerprint}.json"
    if label_file.exists():
        page = FetchedPage.model_validate_json(label_file.read_text(encoding="utf-8"))
        trace("used the saved page", {"raw_file": page.raw_file})
        return page

    # 3. Ask robots.txt.
    if not allowed_by_robots(
        url, run_dir, client=client, wait_seconds=wait_seconds, sleep=sleep
    ):
        trace("refused: robots.txt closes this page or could not be read", {})
        raise RuntimeError(f"Not allowed by robots.txt: {url}")

    # 4. Download the page. Only 200 means that we have all of it.
    reply = polite_get(client, url, wait_seconds=wait_seconds, sleep=sleep)
    if reply.status_code != 200:
        trace("got no page", {"status": reply.status_code})
        raise RuntimeError(f"Status {reply.status_code} instead of 200: {url}")

    # 5. Save the page first and its label last, then trace it.
    page = FetchedPage(
        url=url,
        fetched_at=datetime.datetime.now(datetime.UTC),
        raw_file=f"raw/{fingerprint}.html",
    )
    label_file.parent.mkdir(parents=True, exist_ok=True)
    (run_dir / page.raw_file).write_bytes(reply.content)
    label_file.write_text(page.model_dump_json(), encoding="utf-8")
    trace("downloaded the page", {"status": reply.status_code, "raw_file": page.raw_file})
    return page
