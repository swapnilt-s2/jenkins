"""Block Kit feedback rows for a Jenkins UI triage message.

A click records the button value. It does not file a ticket or change a test.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

VALUE_LIMIT = 2000

BUTTONS: tuple[tuple[str, str, str | None], ...] = (
    ("confirm", "Confirm", "primary"),
    ("wrong_cause", "Wrong cause", "danger"),
    ("missing_evidence", "Missing evidence", None),
)

ACTION_IDS = {
    "confirm": "triage_confirm",
    "wrong_cause": "triage_wrong_cause",
    "missing_evidence": "triage_missing_evidence",
}


def feedback_value(
    *,
    feedback: str,
    job: str,
    build: int,
    tests: list[str],
    classification: str,
    cause: str,
) -> str:
    """JSON string stored on the button. Shorten only the cause past 2000 chars."""
    if feedback not in ACTION_IDS:
        raise ValueError(f"unknown feedback {feedback!r}")
    payload = {
        "feedback": feedback,
        "job": job,
        "build": build,
        "tests": list(tests),
        "classification": classification,
        "cause": cause,
    }
    encoded = _dumps(payload)
    if len(encoded) <= VALUE_LIMIT:
        return encoded
    overhead = len(encoded) - len(cause)
    room = VALUE_LIMIT - overhead
    if room < 1:
        raise ValueError("feedback value exceeds 2000 characters without the cause")
    payload["cause"] = cause[:room]
    encoded = _dumps(payload)
    if len(encoded) > VALUE_LIMIT:
        payload["cause"] = cause[: max(0, room - (len(encoded) - VALUE_LIMIT))]
        encoded = _dumps(payload)
    if len(encoded) > VALUE_LIMIT:
        raise ValueError("feedback value exceeds 2000 characters")
    return encoded


def action_block(
    *,
    job: str,
    build: int,
    group_index: int,
    tests: list[str],
    classification: str,
    cause: str,
) -> dict[str, Any]:
    """One actions row: Confirm, Wrong cause, Missing evidence."""
    elements = []
    for feedback, label, style in BUTTONS:
        button: dict[str, Any] = {
            "type": "button",
            "text": {"type": "plain_text", "text": label},
            "action_id": ACTION_IDS[feedback],
            "value": feedback_value(
                feedback=feedback,
                job=job,
                build=build,
                tests=tests,
                classification=classification,
                cause=cause,
            ),
        }
        if style:
            button["style"] = style
        elements.append(button)
    return {
        "type": "actions",
        "block_id": f"triage_feedback_{build}_{group_index}",
        "elements": elements,
    }


def message_payload(text: str, groups: list[dict[str, Any]]) -> dict[str, Any]:
    """Section 8 markdown plus one actions block per group."""
    blocks: list[dict[str, Any]] = [{"type": "markdown", "text": text}]
    for index, group in enumerate(groups):
        blocks.append(
            action_block(
                job=group["job"],
                build=int(group["build"]),
                group_index=index,
                tests=list(group["tests"]),
                classification=group["classification"],
                cause=group["cause"],
            )
        )
    first_line = text.strip().splitlines()[0] if text.strip() else "Jenkins UI triage"
    return {"text": first_line[:3000], "blocks": blocks}


def record_click(value: str, log_path: Path) -> dict[str, Any]:
    """Append one feedback record. Does not file a ticket or edit a test."""
    payload = json.loads(value)
    feedback = payload.get("feedback")
    if feedback not in ACTION_IDS:
        raise ValueError(f"unknown feedback {feedback!r}")
    record = {
        "feedback": feedback,
        "job": payload.get("job"),
        "build": payload.get("build"),
        "tests": payload.get("tests"),
        "classification": payload.get("classification"),
        "cause": payload.get("cause"),
        "recorded_only": True,
        "jira": None,
        "tests_changed": False,
    }
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(_dumps(record) + "\n")
    return record


def _dumps(payload: dict[str, Any]) -> str:
    return json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
