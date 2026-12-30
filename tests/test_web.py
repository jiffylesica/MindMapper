"""Acceptance tests for section 03: search, fetch and read. No network: the website is pretend."""
import json
from pathlib import Path

import httpx
import pytest

from MindMap.schema import SourceType
from MindMap.tools.fetch import fetch
from MindMap.tools.read import read
from MindMap.tools.search import search
from MindMap.tools.web import make_client, polite_get

SITE = "https://recipes.example"
BREAD_URL = f"{SITE}/bread"
BREAD_HTML = """<html><head><title>Simple bread</title></head><body>
<nav><a href="/">Home</a> <a href="/shop">Shop</a></nav>
<main><article><h1>Simple bread</h1>
<p>Bread needs flour, water, salt and yeast. The yeast makes the dough rise.</p>
<p>Bake the loaf for thirty minutes, until the crust is brown.</p></article></main>
<footer>Buy our aprons!</footer></body></html>"""
ROBOTS = "User-agent: *\nDisallow: /private/\n"
SEARCH_REPLY = {
    "query": {
        "search": [
            {"title": "Sourdough bread", "snippet": 'A <span class="searchmatch">bread</span> &amp; more'},
            {"title": "Bread", "snippet": "A staple food"},
        ]
    }
}


class PretendWeb:
    """Stands in for the internet: holds a few pages and remembers every request."""

    def __init__(self, pages=None):
        self.pages = {
            "/robots.txt": httpx.Response(200, text=ROBOTS),
            "/bread": httpx.Response(200, html=BREAD_HTML),
            "/w/api.php": httpx.Response(200, json=SEARCH_REPLY),
        } | (pages or {})
        self.requests = []
        self.waits = []
        self.client = httpx.Client(
            transport=httpx.MockTransport(self.answer),
            headers={"User-Agent": "MindMapper/0.0 (test)"},
        )

    def answer(self, request):
        self.requests.append(request)
        return self.pages.get(request.url.path, httpx.Response(404))

    def paths(self):
        return [request.url.path for request in self.requests]


def get_page(web, run_dir, url=BREAD_URL):
    return fetch(
        url,
        run_dir,
        client=web.client,
        allowed_domains=["recipes.example"],
        reason="need a recipe",
        wait_seconds=2.0,
        sleep=web.waits.append,
    )


def look_up(web, run_dir, query="bread", **changes):
    return search(
        query,
        run_dir,
        client=web.client,
        reason="need pages",
        wait_seconds=2.0,
        sleep=web.waits.append,
        **changes,
    )


def read_page(page, run_dir):
    return read(
        page, run_dir, trust_tier=5, source_type=SourceType.ARTICLE, reason="need the text"
    )


def events(run_dir):
    return [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines()]


# Group 1: manners


def test_real_client_says_who_we_are():
    client = make_client("MindMapper/0.0 (contact page)")
    assert client.headers["User-Agent"] == "MindMapper/0.0 (contact page)"


def test_waits_before_asking():
    order = []

    def answer(request):
        order.append("ask")
        return httpx.Response(200)

    client = httpx.Client(transport=httpx.MockTransport(answer))
    polite_get(client, BREAD_URL, wait_seconds=2.0, sleep=lambda seconds: order.append(seconds))
    assert order == [2.0, "ask"]


# Group 2: fetching and saving


def test_page_is_saved_exactly_as_it_arrived(tmp_path):
    odd_bytes = b"<p>caf\xe9</p>\r\n"
    web = PretendWeb({"/bread": httpx.Response(200, content=odd_bytes)})
    page = get_page(web, tmp_path)
    assert (tmp_path / page.raw_file).read_bytes() == odd_bytes


def test_page_is_labelled_with_address_and_time(tmp_path):
    page = get_page(PretendWeb(), tmp_path)
    assert page.url == BREAD_URL
    assert page.fetched_at.utcoffset().total_seconds() == 0


def test_every_request_waits_first(tmp_path):
    web = PretendWeb()
    get_page(web, tmp_path)
    assert web.paths() == ["/robots.txt", "/bread"]
    assert web.waits == [2.0, 2.0]


def test_fetch_is_traced(tmp_path):
    page = get_page(PretendWeb(), tmp_path)
    [event] = events(tmp_path)
    assert event["step"] == "fetch"
    assert event["reason"] == "need a recipe"
    assert event["inputs"]["url"] == BREAD_URL
    assert event["outputs"]["raw_file"] == page.raw_file


# Group 3: never asking twice


def test_same_page_is_not_downloaded_twice(tmp_path):
    web = PretendWeb()
    first = get_page(web, tmp_path)
    second = get_page(web, tmp_path)
    assert second == first
    assert web.paths().count("/bread") == 1
    assert len(events(tmp_path)) == 2


def test_two_pages_get_two_files_but_robots_is_asked_once(tmp_path):
    web = PretendWeb({"/soup": httpx.Response(200, html="<p>Soup</p>")})
    bread = get_page(web, tmp_path)
    soup = get_page(web, tmp_path, f"{SITE}/soup")
    assert bread.raw_file != soup.raw_file
    assert web.paths().count("/robots.txt") == 1


# Group 4: staying where we are welcome


@pytest.mark.parametrize(
    "url",
    [
        "https://elsewhere.example/bread",
        "https://elsewhere.example/recipes.example",
        "https://recipes.example.elsewhere.example/bread",
    ],
)
def test_unlisted_site_is_never_contacted(tmp_path, url):
    web = PretendWeb()
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path, url)
    assert web.requests == []
    assert len(events(tmp_path)) == 1  # the refusal is recorded


def test_page_closed_by_robots_is_not_fetched(tmp_path):
    web = PretendWeb({"/private/diary": httpx.Response(200, html=BREAD_HTML)})
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path, f"{SITE}/private/diary")
    assert web.paths() == ["/robots.txt"]
    assert len(events(tmp_path)) == 1


def test_no_robots_file_means_no_rules(tmp_path):
    web = PretendWeb({"/robots.txt": httpx.Response(404)})
    assert get_page(web, tmp_path).url == BREAD_URL


@pytest.mark.parametrize("status", [429, 500, 503])
def test_unreadable_robots_means_stay_away(tmp_path, status):
    web = PretendWeb({"/robots.txt": httpx.Response(status)})
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path)
    assert web.paths() == ["/robots.txt"]


@pytest.mark.parametrize("status", [301, 404, 429, 500])
def test_bad_reply_is_an_error_and_is_not_saved(tmp_path, status):
    web = PretendWeb({"/bread": httpx.Response(status, html="<p>Sorry</p>")})
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path)
    assert list(tmp_path.rglob("*.html")) == []
    assert events(tmp_path)[0]["outputs"]["status"] == status


def test_moved_page_is_not_followed_to_another_site(tmp_path):
    moved = httpx.Response(301, headers={"Location": "https://elsewhere.example/loaf"})
    web = PretendWeb({"/bread": moved, "/loaf": httpx.Response(200, html=BREAD_HTML)})
    with pytest.raises(RuntimeError):
        get_page(web, tmp_path)
    assert web.paths() == ["/robots.txt", "/bread"]


# Group 5: reading


def test_read_keeps_the_article_and_drops_the_rest(tmp_path):
    clean = read_page(get_page(PretendWeb(), tmp_path), tmp_path)
    assert "The yeast makes the dough rise." in clean.text
    assert "Shop" not in clean.text
    assert "aprons" not in clean.text
    assert "<p>" not in clean.text


def test_reference_list_is_left_out_but_footnote_marks_stay(tmp_path):
    with_references = BREAD_HTML.replace("dough rise.", "dough rise.<sup>[1]</sup>").replace(
        "</article>",
        '<ol class="mw-references references"><li>Brook, Ana. The Bread Book.</li></ol>'
        "<p>See also: rolls and buns, which are made in the same way.</p></article>",
    )
    web = PretendWeb({"/bread": httpx.Response(200, html=with_references)})
    text = read_page(get_page(web, tmp_path), tmp_path).text
    assert "The Bread Book" not in text
    assert "dough rise.[1]" in text
    assert "rolls and buns" in text


def test_clean_text_carries_its_source(tmp_path):
    clean = read_page(get_page(PretendWeb(), tmp_path), tmp_path)
    assert clean.source.title == "Simple bread"
    assert clean.source.url == BREAD_URL
    assert clean.source.trust_tier == 5
    assert clean.source.source_type == SourceType.ARTICLE


def test_clean_text_is_saved_and_traced(tmp_path):
    clean = read_page(get_page(PretendWeb(), tmp_path), tmp_path)
    assert (tmp_path / clean.clean_file).read_text(encoding="utf-8") == clean.text
    assert [event["step"] for event in events(tmp_path)] == ["fetch", "read"]


def test_page_without_a_title_uses_its_address(tmp_path):
    untitled = BREAD_HTML.replace("<title>Simple bread</title>", "").replace(
        "<h1>Simple bread</h1>", ""
    )
    web = PretendWeb({"/bread": httpx.Response(200, html=untitled)})
    assert read_page(get_page(web, tmp_path), tmp_path).source.title == BREAD_URL


def test_page_with_no_text_is_an_error(tmp_path):
    web = PretendWeb({"/bread": httpx.Response(200, html="<html><body></body></html>")})
    page = get_page(web, tmp_path)
    with pytest.raises(RuntimeError):
        read_page(page, tmp_path)
    assert events(tmp_path)[-1]["step"] == "read"  # the failure is recorded


# Group 6: searching


def test_search_returns_titles_addresses_and_plain_snippets(tmp_path):
    first, second = look_up(PretendWeb(), tmp_path)
    assert first.title == "Sourdough bread"
    assert first.url == "https://en.wikipedia.org/wiki/Sourdough_bread"
    assert first.snippet == "A bread & more"
    assert second.title == "Bread"


def test_search_asks_politely_for_what_we_want(tmp_path):
    web = PretendWeb()
    look_up(web, tmp_path, "bread & butter", max_results=3)
    [request] = web.requests
    assert request.url.params["srsearch"] == "bread & butter"
    assert request.url.params["srlimit"] == "3"
    assert web.waits == [2.0]


def test_special_characters_in_titles_are_escaped(tmp_path):
    reply = {"query": {"search": [{"title": "Who's hungry?", "snippet": ""}]}}
    [result] = look_up(PretendWeb({"/w/api.php": httpx.Response(200, json=reply)}), tmp_path)
    assert result.url.endswith("hungry%3F")


def test_same_search_is_replayed(tmp_path):
    web = PretendWeb()
    assert look_up(web, tmp_path) == look_up(web, tmp_path)
    assert len(web.requests) == 1
    assert [event["step"] for event in events(tmp_path)] == ["search", "search"]
    look_up(web, tmp_path, max_results=3)  # asking for a different number is a new search
    assert len(web.requests) == 2


def test_no_matches_is_an_empty_list(tmp_path):
    reply = {"query": {"search": []}}
    assert look_up(PretendWeb({"/w/api.php": httpx.Response(200, json=reply)}), tmp_path) == []


@pytest.mark.parametrize(
    "reply",
    [
        httpx.Response(429),
        httpx.Response(200, json={"error": {"code": "ratelimited", "info": "Slow down"}}),
    ],
)
def test_search_error_is_not_mistaken_for_no_matches(tmp_path, reply):
    web = PretendWeb({"/w/api.php": reply})
    for _ in range(2):  # a failed search must not be saved and replayed
        with pytest.raises(RuntimeError):
            look_up(web, tmp_path)
    assert len(web.requests) == 2
    assert len(events(tmp_path)) == 2


# Group 7: being interrupted


def test_interrupted_save_leaves_no_label(tmp_path, monkeypatch):
    def full_disk(path, data):
        raise OSError("disk full")

    web = PretendWeb()
    with monkeypatch.context() as broken:
        broken.setattr(Path, "write_bytes", full_disk)
        with pytest.raises(OSError):
            get_page(web, tmp_path)
    assert list(tmp_path.rglob("*.json")) == []  # a label would promise a page we don't have

    page = get_page(web, tmp_path)  # the disk works again
    assert (tmp_path / page.raw_file).exists()
