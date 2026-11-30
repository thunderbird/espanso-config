#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyperclip>=1.9"]
# ///
"""Print the clipboard text as an email quote after "You wrote:".

Each line of the clipboard text gets "> " at the start. An empty line gets
only ">", so that no line ends with a space. The script does not change
the clipboard. On error, the script prints a message.
"""

from __future__ import annotations

import sys

HEADER = "You wrote:"


def quote(text: str) -> str:
    # Windows uses "\r\n" and old Mac apps use "\r", so make both "\n".
    text = text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
    lines = [f"> {line}" if line.strip() else ">" for line in text.split("\n")]
    return "\n".join([HEADER, *lines])


def write(text: str) -> None:
    # Write UTF-8 bytes with "\n", because text mode on Windows uses the
    # console code page and changes "\n" to "\r\n".
    sys.stdout.buffer.write(text.encode("utf-8"))
    sys.stdout.flush()


def main() -> int:
    import pyperclip

    try:
        # Espanso 2.2.1 crashes on an empty expansion. quote() always
        # returns at least "You wrote:\n>".
        write(quote(pyperclip.paste()))
    except pyperclip.PyperclipException as e:
        # Espanso types stdout, so the user sees the error where they typed the trigger.
        write(f"quote-clipboard error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
