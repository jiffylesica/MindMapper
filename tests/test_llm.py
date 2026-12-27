"""Acceptance tests for section 02: the model wrapper. No network and no money: `send` is fake."""
import json

import pytest

from MindMap.llm import call_llm

REQUEST = {
    "model": "pretend-model",
    "max_tokens": 100,
    "messages": [{"role": "user", "content": "Name one part of a bicycle."}],
}


class FakeSend:
    """Stands in for the real API and counts how often it is used."""

    def __init__(self, stop_reason="end_turn"):
        self.calls = 0
        self.stop_reason = stop_reason

    def __call__(self, request):
        self.calls += 1
        return {
            "content": [
                {"type": "thinking", "thinking": ""},
                {"type": "text", "text": "A wheel."},
            ],
            "stop_reason": self.stop_reason,
            "usage": {"input_tokens": 1000, "output_tokens": 500},
        }


def ask(run_dir, send, request=REQUEST, **changes):
    settings = {
        "step": "extract",
        "reason": "need one part",
        "input_usd_per_mtok": 2.0,
        "output_usd_per_mtok": 10.0,
        "max_usd": 1.0,
    } | changes
    return call_llm(run_dir, request, send=send, **settings)


def events(run_dir):
    return [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines()]


def test_returns_only_the_text_and_the_counts(tmp_path):
    answer = ask(tmp_path, FakeSend())
    assert answer.text == "A wheel."
    assert (answer.input_tokens, answer.output_tokens) == (1000, 500)
    assert answer.stop_reason == "end_turn"
    assert answer.replayed is False


def test_cost_uses_both_prices(tmp_path):
    # 1000 * 2 / 1,000,000  +  500 * 10 / 1,000,000
    assert ask(tmp_path, FakeSend()).cost_usd == pytest.approx(0.007)


def test_request_and_response_are_saved(tmp_path):
    ask(tmp_path, FakeSend())
    [saved] = (tmp_path / "llm").glob("*.json")
    exchange = json.loads(saved.read_text())
    assert exchange["request"] == REQUEST
    assert exchange["response"]["stop_reason"] == "end_turn"


def test_call_is_traced(tmp_path):
    ask(tmp_path, FakeSend())
    [event] = events(tmp_path)
    assert event["step"] == "extract"
    assert event["reason"] == "need one part"
    assert event["cost_usd"] == pytest.approx(0.007)


def test_same_request_is_replayed_for_free(tmp_path):
    send = FakeSend()
    ask(tmp_path, send)
    again = ask(tmp_path, send)
    assert send.calls == 1
    assert again.replayed is True
    assert again.cost_usd == 0.0
    assert again.text == "A wheel."
    assert len(events(tmp_path)) == 2


def test_key_order_does_not_change_the_cache_key(tmp_path):
    send = FakeSend()
    ask(tmp_path, send)
    ask(tmp_path, send, request=dict(reversed(list(REQUEST.items()))))
    assert send.calls == 1


def test_a_changed_request_is_sent_again(tmp_path):
    send = FakeSend()
    ask(tmp_path, send)
    ask(tmp_path, send, request=REQUEST | {"max_tokens": 200})
    assert send.calls == 2


@pytest.mark.parametrize(("max_usd", "spent_usd"), [(0.0, 0.0), (1.0, 1.0)])
def test_no_budget_means_no_call(tmp_path, max_usd, spent_usd):
    send = FakeSend()
    with pytest.raises(RuntimeError):
        ask(tmp_path, send, max_usd=max_usd, spent_usd=spent_usd)
    assert send.calls == 0
    assert len(events(tmp_path)) == 1  # the refusal is recorded


def test_replay_works_with_no_budget(tmp_path):
    send = FakeSend()
    ask(tmp_path, send)
    assert ask(tmp_path, send, max_usd=0.0).replayed is True


@pytest.mark.parametrize("stop_reason", ["max_tokens", "refusal", "tool_use"])
def test_unfinished_answer_fails_loudly_but_is_kept(tmp_path, stop_reason):
    with pytest.raises(RuntimeError):
        ask(tmp_path, FakeSend(stop_reason))
    assert len(list((tmp_path / "llm").glob("*.json"))) == 1
    assert events(tmp_path)[0]["cost_usd"] == pytest.approx(0.007)
