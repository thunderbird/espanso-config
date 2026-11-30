import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "quote_clipboard.py"
spec = importlib.util.spec_from_file_location("quote_clipboard", SCRIPT)
quote_clipboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(quote_clipboard)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("The app crashes.", "You wrote:\n> The app crashes."),
        (
            "The app crashes.\nIt started after the update.",
            "You wrote:\n> The app crashes.\n> It started after the update.",
        ),
        ("First\r\nSecond\r\n", "You wrote:\n> First\n> Second"),
        ("First\rSecond", "You wrote:\n> First\n> Second"),
        ("First\n\nThird", "You wrote:\n> First\n>\n> Third"),
        ("First\n   \nThird", "You wrote:\n> First\n>\n> Third"),
        ("> old quote", "You wrote:\n> > old quote"),
        ("Text\n\n\n", "You wrote:\n> Text"),
        ("  indented", "You wrote:\n>   indented"),
        ("café ☰", "You wrote:\n> café ☰"),
        ("", "You wrote:\n>"),
        ("\n", "You wrote:\n>"),
    ],
)
def test_quote(text, expected):
    assert quote_clipboard.quote(text) == expected
