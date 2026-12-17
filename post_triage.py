"""Print the plain triage message, including the feedback table.

Send the printed text with the text-only Slack sender. There are no buttons.
"""

from __future__ import annotations

import argparse
import sys

from triage_feedback import plain_message


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text-file", required=True, type=argparse.FileType("r"))
    args = parser.parse_args()
    sys.stdout.write(plain_message(args.text_file.read()))


if __name__ == "__main__":
    main()
