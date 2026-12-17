import json
import tempfile
import unittest
from pathlib import Path

import triage_feedback as tf


GROUP = {
    "job": "qe-automations/nomura-prod",
    "build": 144,
    "tests": ["test_alert_table_display[chromium-C418]"],
    "classification": "Test bug",
    "cause": "ack indicator locator does not match the rendered badge",
}


class FeedbackTableTest(unittest.TestCase):
    def test_table_lists_the_instruction_and_three_choices(self) -> None:
        table = tf.feedback_table()
        self.assertEqual(
            tf.PROMPT,
            "Plain message. No buttons. "
            "Use one table option to record your decision: "
            "Confirm, Wrong cause, Missing evidence, or Suggest improvement. "
            "Reply with that choice, or add its reaction: check mark, x, eyes, or bulb. "
            "A reply or reaction only records feedback. "
            "It never files a ticket or changes a test.",
        )
        self.assertEqual(
            tf.NOTE,
            "For additional notes you can add here for each test case. "
            "Name the test case in your reply or reaction and add any free-form note.",
        )
        self.assertIn("Plain message. No buttons.", table)
        self.assertIn(
            "Use one table option to record your decision: "
            "Confirm, Wrong cause, Missing evidence, or Suggest improvement.",
            table,
        )
        self.assertIn("Reply with that choice, or add its reaction: check mark, x, eyes, or bulb.", table)
        self.assertIn("A reply or reaction only records feedback.", table)
        self.assertIn("It never files a ticket or changes a test.", table)
        self.assertLess(
            table.index("Plain message. No buttons."),
            table.index("For additional notes you can add here for each test case."),
        )
        self.assertLess(
            table.index("For additional notes you can add here for each test case."),
            table.index("| Choice | What it means | How to respond |"),
        )
        self.assertIn("Name the test case in your reply or reaction and add any free-form note.", table)
        self.assertIn("| Choice | What it means | How to respond |", table)
        self.assertIn("| Confirm |", table)
        self.assertIn("| Wrong cause |", table)
        self.assertIn("| Missing evidence |", table)
        self.assertIn("| Suggest improvement |", table)
        self.assertIn("systemic issue beyond this single failure", table)
        self.assertIn("Reply `confirm`", table)
        self.assertIn("Reply `wrong cause`", table)
        self.assertIn("Reply `missing evidence`", table)
        self.assertNotIn("action_id", table)
        self.assertNotIn('"type": "actions"', table)

    def test_plain_message_appends_the_table(self) -> None:
        triage = "**Job:** nomura-prod | **Build:** 144\n\n| Case | Class |\n| --- | --- |\n| C418 | Test bug |"
        message = tf.plain_message(triage)
        self.assertTrue(message.startswith(triage))
        self.assertIn(tf.feedback_table(), message)
        self.assertNotIn("blocks", message)

    def test_reply_and_reaction_only_append_a_feedback_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "feedback.jsonl"
            before = set(Path(directory).iterdir())
            reply = tf.record_feedback(
                "wrong cause",
                log_path,
                kind="reply",
                **GROUP,
            )
            reaction = tf.record_feedback(
                "white_check_mark",
                log_path,
                kind="reaction",
                **GROUP,
            )
            self.assertEqual(reply["feedback"], "wrong_cause")
            self.assertEqual(reaction["feedback"], "confirm")
            self.assertIsNone(reply["jira"])
            self.assertFalse(reply["tests_changed"])
            self.assertTrue(reply["recorded_only"])
            written = set(Path(directory).iterdir()) - before
            self.assertEqual(written, {log_path})
            lines = [json.loads(line) for line in log_path.read_text().splitlines()]
            self.assertEqual([line["feedback"] for line in lines], ["wrong_cause", "confirm"])
            suggestion = tf.record_feedback(
                "suggest improvement: share the chat-toggle check across these cases",
                log_path,
                kind="reply",
                **GROUP,
            )
            self.assertEqual(suggestion["feedback"], "improvement")
            self.assertIsNone(suggestion["jira"])
            self.assertFalse(suggestion["tests_changed"])

    def test_unknown_reply_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "feedback.jsonl"
            with self.assertRaises(ValueError):
                tf.record_feedback("ship it", log_path, kind="reply", **GROUP)
            self.assertFalse(log_path.exists())


if __name__ == "__main__":
    unittest.main()
