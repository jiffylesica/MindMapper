"""Acceptance tests for section 02: the append-only trace."""
import json
from datetime import UTC, datetime

import pytest

from MindMap.trace import write_trace_event


def write(run_dir, **changes):
    event = {
        "step": "bake",
        "decided_by": "code",
        "decision": "set oven to 180",
        "reason": "recipe says so",
        "inputs": {"recipe": "bread"},
        "outputs": {"ok": True},
    } | changes
    write_trace_event(run_dir, **event)


def read_events(run_dir):
    return [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines()]


def test_one_event_is_one_json_line_with_every_field(tmp_path):
    write(tmp_path)
    [event] = read_events(tmp_path)
    assert set(event) == {
        "timestamp", "step", "decided_by", "decision", "reason", "inputs", "outputs", "cost_usd",
    }
    assert event["inputs"] == {"recipe": "bread"}
    assert event["cost_usd"] == 0.0


def test_timestamp_is_utc(tmp_path):
    before = datetime.now(UTC)
    write(tmp_path)
    stamp = datetime.fromisoformat(read_events(tmp_path)[0]["timestamp"])
    assert stamp.utcoffset().total_seconds() == 0
    assert before <= stamp <= datetime.now(UTC)


def test_later_events_are_appended_not_overwritten(tmp_path):
    write(tmp_path, step="first")
    first_line = (tmp_path / "trace.jsonl").read_text()
    write(tmp_path, step="second")
    assert (tmp_path / "trace.jsonl").read_text().startswith(first_line)
    assert [e["step"] for e in read_events(tmp_path)] == ["first", "second"]


def test_missing_run_folder_is_created(tmp_path):
    write(tmp_path / "runs" / "abc")
    assert (tmp_path / "runs" / "abc" / "trace.jsonl").exists()


def test_text_with_newlines_stays_on_one_line(tmp_path):
    write(tmp_path, reason="line one\nline two")
    assert len(read_events(tmp_path)) == 1


def test_unsaveable_value_fails_and_leaves_earlier_lines_intact(tmp_path):
    write(tmp_path)
    before = (tmp_path / "trace.jsonl").read_text()
    with pytest.raises(TypeError):
        write(tmp_path, inputs={"oven": object()})
    assert (tmp_path / "trace.jsonl").read_text() == before
