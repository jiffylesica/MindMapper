"""Try the tools on one real page: fetch, read, extract, verify. No agent.

    .venv/bin/python -m MindMap.one_page URL --topic "TOPIC"              free
    .venv/bin/python -m MindMap.one_page URL --topic "TOPIC" --ask-model  costs money

Add --model NAME to use another model from config/MindMap.toml.

Tests: tests/test_one_page.py. Walkthrough: docs/walkthroughs/18-first-page/0-overview.md.
"""
import argparse
import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx

from MindMap.config import ModelSettings, Settings, load_settings
from MindMap.llm import anthropic_send
from MindMap.pipeline.verify import VerifiedPage, verify
from MindMap.tools.extract import build_request, extract
from MindMap.tools.fetch import fetch
from MindMap.tools.read import CleanPage, read
from MindMap.tools.web import make_client
from MindMap.trace import write_trace_event

RUN_DIR = Path("runs/one-page")
REASON = "trying the tools on one real page"

# Anthropic's figure is about 2.5 characters per token for current models. It's an average.
# https://platform.claude.com/docs/en/models/overview
CHARACTERS_PER_TOKEN = 2.5


def spent_so_far(run_dir: Path) -> float:
    """Add up the costs in the diary, so that the limit also counts earlier tries."""
    diary = run_dir / "trace.jsonl"
    if not diary.exists():
        return 0.0
    lines = diary.read_text(encoding="utf-8").splitlines()
    return sum(json.loads(line)["cost_usd"] for line in lines)


def highest_cost(page: CleanPage, topic: str, name: str, model: ModelSettings) -> float:
    """Estimate the cost of one question if the answer is as long as we allow."""
    request = build_request(page, topic=topic, model=name, max_tokens=model.max_tokens)
    input_tokens = len(json.dumps(request, ensure_ascii=False)) / CHARACTERS_PER_TOKEN
    if model.max_input_tokens is not None and input_tokens > model.max_input_tokens:
        raise RuntimeError(f"Page too long for {name}: about {input_tokens:.0f} tokens")
    input_cost = input_tokens * model.input_usd_per_mtok / 1_000_000
    return input_cost + model.max_tokens * model.output_usd_per_mtok / 1_000_000


def get_clean_page(
    url: str,
    run_dir: Path,
    *,
    settings: Settings,
    client: httpx.Client,
    sleep: Callable[[float], None],
) -> CleanPage:
    """Fetch and read one page from a site in the settings. Costs nothing."""
    site = settings.sites.get(urlsplit(url).hostname or "")
    if site is None:
        raise RuntimeError(f"Site not in config/MindMap.toml: {url}")
    raw_page = fetch(
        url,
        run_dir,
        client=client,
        allowed_domains=list(settings.sites),
        reason=REASON,
        wait_seconds=settings.politeness.seconds_between_requests,
        sleep=sleep,
    )
    return read(
        raw_page,
        run_dir,
        trust_tier=site.trust_tier,
        source_type=site.source_type,
        reason=REASON,
    )


def show(page: VerifiedPage) -> None:
    """Print each finding with its proof, and what was thrown out."""
    findings = page.findings
    print(f"\nCONCEPTS ({len(findings.concepts)})")
    for concept in findings.concepts:
        print(f"\n  {concept.name}   also: {', '.join(concept.other_names) or '-'}")
        print(f"    meaning: {concept.definition}")
        print(f"    quote:   {concept.excerpt}")
    print(f"\nPEOPLE ({len(findings.people)})")
    for person in findings.people:
        print(f"\n  {person.name}: {person.why_they_matter}")
        print(f"    quote:   {person.excerpt}")
    print(f"\nLINKS ({len(findings.links)})")
    for link in findings.links:
        print(f"\n  {link.from_concept} | {link.link_type.value} | {link.to_concept}")
        print(f"    quote:   {link.excerpt}")
    print(f"\nTHROWN OUT ({len(page.rejected)})")
    for item in page.rejected:
        print(f"\n  {item.kind}: {item.name}")
        print(f"    {item.problem}: {item.text}")


def main(
    arguments: list[str] | None = None,
    *,
    run_dir: Path = RUN_DIR,
    settings: Settings | None = None,
    client: httpx.Client | None = None,
    send: Callable[[dict[str, Any]], dict[str, Any]] = anthropic_send,
    sleep: Callable[[float], None] = time.sleep,
) -> None:
    """Run the free steps. Ask the model only with --ask-model, and only within the budget."""
    parser = argparse.ArgumentParser(prog="one_page", description="Try the tools on one page.")
    parser.add_argument("url")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--ask-model", action="store_true", help="costs money")
    parser.add_argument("--model", help="a model from config/MindMap.toml")
    choices = parser.parse_args(arguments)
    settings = settings or load_settings()
    client = client or make_client(settings.politeness.user_agent)
    name = choices.model or settings.tasks.extract
    if name not in settings.models:
        raise RuntimeError(f"Model not in config/MindMap.toml: {name}")
    model = settings.models[name]

    # 1. The free part: get the page, and say what a question would cost.
    page = get_clean_page(choices.url, run_dir, settings=settings, client=client, sleep=sleep)
    spent = spent_so_far(run_dir)
    cost = highest_cost(page, choices.topic, name, model)
    print(f"Page:  {page.source.title} ({len(page.text)} characters)")
    print(f"Text:  {run_dir / page.clean_file}")
    print(f"Model: {name}")
    print(f"One question costs at most about ${cost:.2f}.")
    print(f"Spent so far: ${spent:.2f} of ${settings.budget.max_usd:.2f}.")
    if not choices.ask_model:
        print("The model was not asked. Add --ask-model to ask it.")
        return

    # 2. The paid part. call_llm only looks back at what was spent, so look ahead here too.
    # It calls this function only for a new question: a saved answer is free and always allowed.
    def send_within_budget(request: dict[str, Any]) -> dict[str, Any]:
        if spent + cost > settings.budget.max_usd:
            write_trace_event(
                run_dir,
                step="one_page",
                decided_by="code",
                decision="refused to call the model: it could go over the budget",
                reason=REASON,
                inputs={"url": choices.url, "topic": choices.topic},
                outputs={"spent_usd": spent, "highest_cost_usd": cost},
            )
            raise RuntimeError("This question could go over max_usd in config/MindMap.toml")
        return send(request)

    started = time.monotonic()
    extraction = extract(
        page,
        run_dir,
        topic=choices.topic,
        send=send_within_budget,
        model=name,
        max_tokens=model.max_tokens,
        reason=REASON,
        input_usd_per_mtok=model.input_usd_per_mtok,
        output_usd_per_mtok=model.output_usd_per_mtok,
        max_usd=settings.budget.max_usd,
        spent_usd=spent,
    )
    seconds = time.monotonic() - started
    verified = verify(extraction, run_dir, reason=REASON)
    show(verified)

    # 3. Keep one result for each model, to compare them. verified/ only has the latest.
    file_name = f"{Path(page.clean_file).stem}-{name}.json"
    result_file = run_dir / "by_model" / file_name
    result_file.parent.mkdir(parents=True, exist_ok=True)
    result_file.write_text(verified.model_dump_json(indent=2), encoding="utf-8")
    print(f"\nThis question cost ${extraction.cost_usd:.4f} and took {seconds:.0f} seconds.")
    print(f"Saved in {result_file}")


if __name__ == "__main__":
    main()
