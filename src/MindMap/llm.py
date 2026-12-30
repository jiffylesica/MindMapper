"""Every question to a model goes through call_llm; only this file uses Anthropic (section 02).

Spec: docs/lectures/02-llm-client-and-trace/0-overview.md, section 7. Tests: tests/test_llm.py.
"""
import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import anthropic
from pydantic import BaseModel

from MindMap.trace import write_trace_event


class LLMResponse(BaseModel):
    """What the rest of the app gets back from a model call."""

    text: str
    input_tokens: int
    output_tokens: int
    stop_reason: str
    cost_usd: float
    replayed: bool


def call_llm(
    run_dir: Path,
    request: dict[str, Any],
    *,
    send: Callable[[dict[str, Any]], dict[str, Any]],
    step: str,
    reason: str,
    input_usd_per_mtok: float,
    output_usd_per_mtok: float,
    max_usd: float,
    spent_usd: float = 0.0,
) -> LLMResponse:
    """Answer `request` from the saved copy, or call `send`, save the exchange and trace it.

    Refuses to call `send` when the budget is used up.
    """
    # 1. Fingerprint the request. Sorted keys: the same request always gives the same text.
    request_text = json.dumps(request, sort_keys=True)
    fingerprint = hashlib.sha256(request_text.encode()).hexdigest()
    saved_file = run_dir / "llm" / f"{fingerprint}.json"
    trace_inputs = {"model": request["model"], "saved_file": f"llm/{fingerprint}.json"}

    # 2. Look for a saved reply. This comes before the budget check because replays are free.
    replayed = saved_file.exists()
    if replayed:
        response = json.loads(saved_file.read_text())["response"]
    else:
        # 3. Check the budget before spending anything.
        if spent_usd >= max_usd:
            write_trace_event(
                run_dir,
                step=step,
                decided_by="code",
                decision="refused to call the model: budget used up",
                reason=reason,
                inputs=trace_inputs,
                outputs={"spent_usd": spent_usd, "max_usd": max_usd},
            )
            raise RuntimeError(f"Budget used up: spent {spent_usd} of {max_usd} dollars")

        # 4. Send the request, then save both sides of the exchange.
        response = send(request)
        saved_file.parent.mkdir(parents=True, exist_ok=True)
        saved_file.write_text(json.dumps({"request": request, "response": response}, indent=2))

    # 5. Work out the cost and write the trace, even if the answer turns out to be unfinished.
    input_tokens = response["usage"]["input_tokens"]
    output_tokens = response["usage"]["output_tokens"]
    stop_reason = response["stop_reason"]
    if replayed:
        cost_usd = 0.0
    else:
        input_cost = input_tokens * input_usd_per_mtok / 1_000_000
        output_cost = output_tokens * output_usd_per_mtok / 1_000_000
        cost_usd = input_cost + output_cost
    write_trace_event(
        run_dir,
        step=step,
        decided_by="code",
        decision="replayed the saved reply" if replayed else "called the model",
        reason=reason,
        inputs=trace_inputs,
        outputs={
            "stop_reason": stop_reason,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        },
        cost_usd=cost_usd,
    )

    # 6. Only a finished answer may be used.
    if stop_reason != "end_turn":
        raise RuntimeError(f"Unfinished answer: stop_reason is {stop_reason!r}, see {saved_file}")
    text = "".join(block["text"] for block in response["content"] if block["type"] == "text")
    return LLMResponse(
        text=text,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        stop_reason=stop_reason,
        cost_usd=cost_usd,
        replayed=replayed,
    )


def anthropic_send(request: dict[str, Any]) -> dict[str, Any]:
    """Send one request to the Claude API and return the response as a plain dict."""
    client = anthropic.Anthropic()
    message = client.messages.create(**request)
    return message.to_dict()
