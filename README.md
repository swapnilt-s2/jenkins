# jenkins

The triage reply is one plain Slack message with no buttons. The reviewer replies with one table row — Confirm, Wrong cause, Missing evidence, or Suggest improvement — and names the test case. Reactions are ignored. A reply only records feedback. It never files a ticket or changes a test. Open items go under Needs manual review.

`post_triage.py --text-file writeup.md` prints that message. Send the printed text with the text-only Slack sender.

`automation-prompt.md` is the automation instruction text. Section 9 tells the agent to append that plain message. Paste the file into the Cursor automation. There are no buttons.

The workflow triages only `qe-automations/nomura-prod` and `qe-automations/spg-noc`. Triage a failing set at least once. On a later run, skip the triage and do not post only when that same failed or broken set was already triaged and the same tests failed on the previous build. Matching Allure totals alone is not enough.
