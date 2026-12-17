import json
import tempfile
import unittest
from pathlib import Path

import triage_feedback as tf


GROUP = {
    "job": "qe-automations/nomura-prod",
    "build": 144,
    "tests": [
        "test_selector_ai_chat_drilldown[chromium-C448]",
        "test_selector_ai_chat_drilldown[chromium-C449]",
    ],
    "classification": "Product bug",
    "cause": "chatbotToggleButton is not attached",
}


class FeedbackBlocksTest(unittest.TestCase):
    def test_row_has_three_buttons_in_order(self) -> None:
        block = tf.action_block(
            job=GROUP["job"],
            build=144,
            group_index=1,
            tests=GROUP["tests"],
            classification=GROUP["classification"],
            cause=GROUP["cause"],
        )
        self.assertEqual(block["type"], "actions")
        self.assertEqual(block["block_id"], "triage_feedback_144_1")
        labels = [element["text"]["text"] for element in block["elements"]]
        self.assertEqual(labels, ["Confirm", "Wrong cause", "Missing evidence"])
        self.assertEqual(
            [element["action_id"] for element in block["elements"]],
            ["triage_confirm", "triage_wrong_cause", "triage_missing_evidence"],
        )
        self.assertEqual(block["elements"][0]["style"], "primary")
        self.assertEqual(block["elements"][1]["style"], "danger")
        self.assertNotIn("style", block["elements"][2])

    def test_value_keeps_job_build_and_tests_when_cause_is_shortened(self) -> None:
        value = tf.feedback_value(
            feedback="confirm",
            job=GROUP["job"],
            build=144,
            tests=GROUP["tests"],
            classification=GROUP["classification"],
            cause="x" * 5000,
        )
        self.assertLessEqual(len(value), 2000)
        payload = json.loads(value)
        self.assertEqual(payload["job"], GROUP["job"])
        self.assertEqual(payload["build"], 144)
        self.assertEqual(payload["tests"], GROUP["tests"])
        self.assertTrue(payload["cause"])

    def test_message_places_actions_after_the_markdown(self) -> None:
        text = "**Job:** nomura-prod\n\n| Case | Class |\n| --- | --- |\n| C418 | Test bug |"
        payload = tf.message_payload(text, [GROUP, {**GROUP, "classification": "Test bug"}])
        self.assertEqual(payload["blocks"][0]["type"], "markdown")
        self.assertEqual(payload["blocks"][0]["text"], text)
        self.assertEqual([block["type"] for block in payload["blocks"][1:]], ["actions", "actions"])

    def test_click_only_appends_a_feedback_record(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            log_path = Path(directory) / "feedback.jsonl"
            before = set(Path(directory).iterdir())
            value = tf.feedback_value(
                feedback="wrong_cause",
                job=GROUP["job"],
                build=144,
                tests=GROUP["tests"],
                classification=GROUP["classification"],
                cause=GROUP["cause"],
            )
            record = tf.record_click(value, log_path)
            self.assertEqual(record["feedback"], "wrong_cause")
            self.assertTrue(record["recorded_only"])
            self.assertIsNone(record["jira"])
            self.assertFalse(record["tests_changed"])
            written = set(Path(directory).iterdir()) - before
            self.assertEqual(written, {log_path})
            stored = json.loads(log_path.read_text().strip())
            self.assertEqual(stored["tests"], GROUP["tests"])


if __name__ == "__main__":
    unittest.main()
