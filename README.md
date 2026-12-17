# jenkins

The triage reply is a markdown block plus one Block Kit actions row per group. `slack_send_message` cannot attach those rows. Post with `post_triage.py` and `SLACK_BOT_TOKEN` instead.

Each row is Confirm (primary), Wrong cause (danger), then Missing evidence. The button value is JSON (`feedback`, `job`, `build`, `tests`, `classification`, `cause`). A click is recorded by `triage_feedback.record_click` and does not file a ticket or change a test.
