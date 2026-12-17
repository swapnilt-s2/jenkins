"""Post a triage message with Block Kit feedback buttons.

Uses chat.postMessage. The Slack MCP sender accepts text only, so it cannot
attach these buttons. Requires SLACK_BOT_TOKEN in the environment.

A button click is delivered to the Slack app's interactivity URL. The handler
must call triage_feedback.record_click and then stop. The click is a feedback
record, not approval to file a ticket or change a test.
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.request

from triage_feedback import message_payload


def post_message(
    *,
    token: str,
    channel: str,
    text: str,
    groups: list[dict],
    thread_ts: str | None = None,
) -> dict:
    payload = message_payload(text, groups)
    body = {
        "channel": channel,
        "text": payload["text"],
        "blocks": payload["blocks"],
        "unfurl_links": False,
        "unfurl_media": False,
    }
    if thread_ts:
        body["thread_ts"] = thread_ts
    request = urllib.request.Request(
        "https://slack.com/api/chat.postMessage",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=utf-8",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode())
    if not result.get("ok"):
        raise RuntimeError(result.get("error") or "chat.postMessage failed")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", required=True)
    parser.add_argument("--thread-ts")
    parser.add_argument("--text-file", required=True, type=argparse.FileType("r"))
    parser.add_argument("--groups-file", required=True, type=argparse.FileType("r"))
    args = parser.parse_args()
    token = os.environ.get("SLACK_BOT_TOKEN", "")
    if not token:
        raise SystemExit("SLACK_BOT_TOKEN is not set")
    result = post_message(
        token=token,
        channel=args.channel,
        text=args.text_file.read(),
        groups=json.load(args.groups_file),
        thread_ts=args.thread_ts,
    )
    print(result.get("ts", ""))


if __name__ == "__main__":
    main()
