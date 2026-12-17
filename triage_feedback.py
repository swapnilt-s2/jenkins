"""Plain-text feedback table for a Jenkins UI triage message.

The triage person replies or reacts. That records feedback only.
It does not file a ticket or change a test.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

CHOICES: tuple[tuple[str, str, str, str], ...] = (
    (
        "confirm",
        "Confirm",
        "The stated cause is correct.",
        "Reply `confirm`, or react with :white_check_mark:",
    ),
    (
        "wrong_cause",
        "Wrong cause",
        "The failure is misclassified or the cause is wrong.",
        "Reply `wrong cause`, or react with :x:",
    ),
    (
        "missing_evidence",
        "Missing evidence",
        "The diagnosis lacked proof.",
        "Reply `missing evidence`, or react with :eyes:",
    ),
)

INSTRUCTION = (
    "Manually triage every failure before filing, fixing, quarantining, or closing. "
    "A reply or reaction only records feedback. "
    "It does not approve filing a ticket or changing a test."
)

_REPLY_ALIASES = {
    "confirm": "confirm",
    "wrong cause": "wrong_cause",
    "wrong_cause": "wrong_cause",
    "missing evidence": "missing_evidence",
    "missing_evidence": "missing_evidence",
}

_REACTION_ALIASES = {
    "white_check_mark": "confirm",
    "heavy_check_mark": "confirm",
    "x": "wrong_cause",
    "negative_squared_cross_mark": "wrong_cause",
    "eyes": "missing_evidence",
}


def feedback_table() -> str:
    """Markdown table of the instruction and the three reply choices."""
    rows = [
        "| Choice | What it means | How to respond |",
        "| --- | --- | --- |",
        "| Instruction | "
        + _cell(INSTRUCTION)
        + " | Reply in this thread, or add one reaction. |",
    ]
    for _key, label, meaning, how in CHOICES:
        rows.append(f"| {_cell(label)} | {_cell(meaning)} | {_cell(how)} |")
    return "\n".join(rows)


def plain_message(triage_text: str) -> str:
    """Triage write-up plus the feedback table, as one plain message."""
    body = triage_text.rstrip()
    if body:
        return f"{body}\n\n{feedback_table()}\n"
    return feedback_table() + "\n"


def record_feedback(
    response: str,
    log_path: Path,
    *,
    job: str,
    build: int,
    tests: list[str],
    classification: str,
    cause: str,
    kind: str = "reply",
) -> dict[str, Any]:
    """Append one feedback record. Does not file a ticket or edit a test."""
    if kind not in ("reply", "reaction"):
        raise ValueError(f"unknown feedback kind {kind!r}")
    feedback = _parse(response, kind)
    record = {
        "feedback": feedback,
        "kind": kind,
        "response": response,
        "job": job,
        "build": build,
        "tests": list(tests),
        "classification": classification,
        "cause": cause,
        "recorded_only": True,
        "jira": None,
        "tests_changed": False,
    }
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, separators=(",", ":"), ensure_ascii=False) + "\n")
    return record


def _parse(response: str, kind: str) -> str:
    key = response.strip().lower()
    if kind == "reaction":
        key = key.strip(":")
        feedback = _REACTION_ALIASES.get(key)
    else:
        key = re.sub(r"\s+", " ", key).strip("`*_")
        feedback = _REPLY_ALIASES.get(key)
    if feedback is None:
        raise ValueError(f"unknown {kind} {response!r}")
    return feedback


def _cell(text: str) -> str:
    return text.replace("|", "\\|")
