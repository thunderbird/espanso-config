import json
import os
import sys
from pathlib import Path

import pytest

AUTOKEY = Path(__file__).resolve().parent.parent / "linux" / "autokey"
sys.path.insert(0, str(AUTOKEY))

from links import clipboard_commands, is_wayland  # noqa: E402

WAYLAND = AUTOKEY / "Links"
X11 = AUTOKEY / "LinksX11"


@pytest.mark.parametrize(
    "environ, expected",
    [
        ({"WAYLAND_DISPLAY": "wayland-0", "XDG_SESSION_TYPE": "wayland"}, True),
        ({"WAYLAND_DISPLAY": "wayland-0"}, True),
        ({"XDG_SESSION_TYPE": "wayland"}, True),
        ({"XDG_SESSION_TYPE": "x11", "DISPLAY": ":0"}, False),
        ({"DISPLAY": ":0"}, False),
        ({"WAYLAND_DISPLAY": "", "XDG_SESSION_TYPE": "x11"}, False),
    ],
)
def test_is_wayland(environ, expected):
    assert is_wayland(environ) is expected


def test_clipboard_commands():
    assert clipboard_commands(True)["read"][0] == "wl-paste"
    assert clipboard_commands(True)["write"][0] == "wl-copy"
    x11 = clipboard_commands(False)
    assert {command[0] for command in x11.values()} == {"xclip"}
    assert all("clipboard" in command for command in x11.values())


def x11_name(name):
    # Upstream AutoKey reads the settings of "X.py" from ".X.json" and of the
    # folder from ".folder.json". AutoKey for Wayland reads "X.json".
    return "." + name if name.endswith(".json") else name


def test_x11_folder_has_the_same_files():
    assert sorted(p.name for p in X11.iterdir()) == sorted(x11_name(p.name) for p in WAYLAND.iterdir())


@pytest.mark.parametrize("name", sorted(p.name for p in WAYLAND.glob("*.py")))
def test_x11_scripts_are_links_to_the_wayland_scripts(name):
    # The scripts find the repo modules with realpath, so a link works.
    # Git on Windows can check out a symlink as a file with the target path.
    path = X11 / name
    target = os.readlink(path) if path.is_symlink() else path.read_text()
    assert target == f"../Links/{name}"


@pytest.mark.parametrize("name", sorted(p.name for p in WAYLAND.glob("*.json")))
def test_x11_hotkeys_use_super(name):
    # Upstream AutoKey on X11 reports the Super key as <super>. The Wayland
    # fork reports it as <meta>, and on X11 <meta> is often the Alt key.
    wayland = json.loads((WAYLAND / name).read_text())
    x11 = json.loads((X11 / x11_name(name)).read_text())
    modifiers = wayland["hotkey"]["modifiers"]
    expected = dict(wayland)
    expected["hotkey"] = dict(wayland["hotkey"], modifiers=sorted("<super>" if m == "<meta>" else m for m in modifiers))
    assert x11 == expected
    assert x11["hotkey"]["modifiers"] == sorted(x11["hotkey"]["modifiers"])


def test_keys_down():
    from x11keys import keys_down

    assert keys_down(bytes(32)) == set()
    keymap = bytearray(32)
    for code in (37, 133, 255):
        keymap[code // 8] |= 1 << (code % 8)
    assert keys_down(keymap) == {37, 133, 255}
