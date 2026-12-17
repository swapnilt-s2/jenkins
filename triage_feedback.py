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
    (
        "improvement",
        "Improvement",
        "A systemic issue beyond this single failure.",
        "Reply `improvement` plus the suggestion, or react with :bulb:",
    ),
)

PROMPT = (
    "There are no buttons. This is a plain message. "
    "Use one option in the table to record your triage decision: "
    "Confirm, Wrong cause, Missing evidence, or Improvement. "
    "Reply with that choice, or add the matching reaction: "
    "a check mark for Confirm, an x for Wrong cause, eyes for Missing evidence, "
    "or a bulb for Improvement. "
    "Choosing one is how you record the decision. "
    "A reply or reaction only records feedback. "
    "It never files a ticket or changes a test. "
    "Triage every failure yourself before filing, fixing, quarantining, or closing."
)

NOTE = (
    "For additional notes you can add here for each test case. "
    "In your reply or reaction, name the test case and add any free-form note you want attached to it."
)

_REACTION_ALIASES = {
    "white_check_mark": "confirm",
    "heavy_check_mark": "confirm",
    "x": "wrong_cause",
    "negative_squared_cross_mark": "wrong_cause",
    "eyes": "missing_evidence",
    "bulb": "improvement",
}


def feedback_table() -> str:
    """Direct prompt plus the three reply choices."""
    rows = [
        PROMPT,
        "",
        NOTE,
        "",
        "| Choice | What it means | How to respond |",
        "| --- | --- | --- |",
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
        if feedback is None:
            feedback = _choice_prefix(key, _REACTION_PREFIXES)
    else:
        key = re.sub(r"\s+", " ", key).strip("`*_")
        feedback = _choice_prefix(key, _REPLY_PREFIXES)
    if feedback is None:
        raise ValueError(f"unknown {kind} {response!r}")
    return feedback


_REPLY_PREFIXES = (
    ("improvement suggestion", "improvement"),
    ("improvement", "improvement"),
    ("missing evidence", "missing_evidence"),
    ("missing_evidence", "missing_evidence"),
    ("wrong cause", "wrong_cause"),
    ("wrong_cause", "wrong_cause"),
    ("confirm", "confirm"),
)

_REACTION_PREFIXES = (
    ("white_check_mark", "confirm"),
    ("heavy_check_mark", "confirm"),
    ("negative_squared_cross_mark", "wrong_cause"),
    ("eyes", "missing_evidence"),
    ("bulb", "improvement"),
    ("x", "wrong_cause"),
)


def _choice_prefix(key: str, prefixes: tuple[tuple[str, str], ...]) -> str | None:
    for prefix, feedback in prefixes:
        if key == prefix or key.startswith(prefix + " ") or key.startswith(prefix + ":"):
            return feedback
    return None


def _cell(text: str) -> str:
    return text.replace("|", "\\|")
