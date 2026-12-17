# jenkins

The triage reply is one plain Slack message. After the write-up, a markdown table tells the person to triage manually and gives three responses: Confirm, Wrong cause, and Missing evidence. They reply in the thread or add the named reaction. That records feedback only. It does not file a ticket or change a test.

`post_triage.py --text-file writeup.md` prints that message. Send the printed text with the text-only Slack sender.
