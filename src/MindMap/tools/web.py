"""Shared web manners for the search and fetch tools (section 03).

Spec: docs/lectures/03-getting-pages/0-overview.md, section 7. Tests: tests/test_web.py, group 1.
"""
import time
from collections.abc import Callable

import httpx


def make_client(user_agent: str) -> httpx.Client:
    """Return the real web client: it says who we are and gives up after 20 seconds of silence."""
    return httpx.Client(headers={"User-Agent": user_agent}, timeout=20.0)


def polite_get(
    client: httpx.Client,
    url: str,
    *,
    params: dict[str, str | int] | None = None,
    wait_seconds: float,
    sleep: Callable[[float], None] = time.sleep,
) -> httpx.Response:
    """Wait, then make one GET request. Every request the app makes to a website goes through here."""
    sleep(wait_seconds)
    return client.get(url, params=params)
