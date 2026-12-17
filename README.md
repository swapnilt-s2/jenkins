# jenkins

The triage reply is one plain Slack message with no buttons. The prompt tells the triager to use one table row — Confirm, Wrong cause, Missing evidence, or Suggest improvement — by replying or reacting: check mark, x, eyes, or bulb. A note line lets them add a free-form note per test case. A reply or reaction only records feedback. It never files a ticket or changes a test.

`post_triage.py --text-file writeup.md` prints that message. Send the printed text with the text-only Slack sender.

`automation-prompt.md` is the automation instruction text. Section 9 tells the agent to append that plain message. Paste the file into the Cursor automation. There are no buttons.
