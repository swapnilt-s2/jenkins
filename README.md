# jenkins

The triage reply is one plain Slack message with no buttons. After the write-up, a direct prompt tells the triager to use one table row — Confirm, Wrong cause, Missing evidence, or Improvement — and to reply with that choice or add the matching reaction (check mark, x, eyes, or bulb). A reply or reaction only records feedback. It never files a ticket or changes a test.

`post_triage.py --text-file writeup.md` prints that message. Send the printed text with the text-only Slack sender.
