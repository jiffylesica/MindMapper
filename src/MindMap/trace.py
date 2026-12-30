"""Append-only trace.jsonl writer (section 02).

Spec: docs/lectures/02-llm-client-and-trace/0-overview.md, section 7. Tests: tests/test_trace.py.
"""
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def write_trace_event(
    run_dir: Path,
    *,
    step: str,
    decided_by: str,
    decision: str,
    reason: str,
    inputs: dict[str, Any],
    outputs: dict[str, Any],
    cost_usd: float = 0.0,
) -> None:
    """Append one JSON line to <run_dir>/trace.jsonl with a UTC timestamp.

    Must never rewrite or truncate earlier lines.
    """
    event = {
        "timestamp": datetime.now(UTC).isoformat(),
        "step": step,
        "decided_by": decided_by,
        "decision": decision,
        "reason": reason,
        "inputs": inputs,
        "outputs": outputs,
        "cost_usd": cost_usd,
    }
    # Turn it into text before opening the file, so a bad value can't leave half a line behind.
    line = json.dumps(event)

    run_dir.mkdir(parents=True, exist_ok=True)
    with (run_dir / "trace.jsonl").open("a") as file:
        file.write(line + "\n")
