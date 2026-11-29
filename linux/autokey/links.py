"""Hotkey logic that turns the selection into a link, as the macOS Quick
Actions and windows/autohotkey/links.ahk do. The AutoKey scripts in
Links/ call link_hotkey, and the page link scripts call page_hotkey.

Copies the selection with Ctrl+C and makes the links with make_links.
If nothing is selected, uses the text that was on the clipboard, because
Google Docs gives an empty selection to the macOS Quick Actions.

markdown mode replaces the selection with the Markdown link and restores
the clipboard text. If nothing was selected, it only copies the link.
html mode copies the HTML link with the Markdown link as plain text, and
does not change the selection.
On error, shows a notification and does not change the selection or the
clipboard.
"""

import importlib
import os
import shutil
import subprocess
import time

import page_link
import x11keys
from copy_html import copy_html

# The AutoKey scripts reload this module, so reload x11keys too.
importlib.reload(x11keys)

COPY_TIMEOUT = 1.0
PASTE_DELAY = 0.3


def is_wayland(environ=None):
    """Return True in a Wayland session, False in an X11 session."""
    environ = os.environ if environ is None else environ
    return bool(environ.get("WAYLAND_DISPLAY")) or environ.get("XDG_SESSION_TYPE") == "wayland"


def clipboard_commands(wayland):
    """Return the commands that read, write, and clear the clipboard text.

    Wayland uses wl-clipboard. X11 uses xclip, because wl-copy does not
    work without a Wayland compositor. xclip cannot clear the clipboard,
    so "clear" copies an empty text.
    """
    if wayland:
        return {
            "read": ["wl-paste", "--no-newline", "--type", "text/plain;charset=utf-8"],
            "write": ["wl-copy", "--type", "text/plain;charset=utf-8"],
            "clear": ["wl-copy", "--clear"],
        }
    return {
        "read": ["xclip", "-selection", "clipboard", "-out", "-target", "UTF8_STRING"],
        "write": ["xclip", "-selection", "clipboard", "-in"],
        "clear": ["xclip", "-selection", "clipboard", "-in"],
    }


def missing_clipboard_tool():
    """Return the name of the missing clipboard program, or None."""
    program = clipboard_commands(is_wayland())["read"][0]
    return None if shutil.which(program) else program


def read_clipboard():
    """Return the clipboard text, or "" if the clipboard has no text."""
    result = subprocess.run(clipboard_commands(is_wayland())["read"], capture_output=True)
    if result.returncode != 0:
        return ""
    return result.stdout.decode("utf-8", "replace")


def write_clipboard(text):
    # xclip keeps a background process that owns the clipboard, so its
    # output must not go to a pipe that subprocess waits for.
    subprocess.run(
        clipboard_commands(is_wayland())["write"], input=text.encode("utf-8"),
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )


def clear_clipboard():
    subprocess.run(
        clipboard_commands(is_wayland())["clear"], input=b"",
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )


def send_ctrl_key(keyboard, key):
    """Press Ctrl+key in the active app.

    On X11, AutoKey sends synthetic key events, which VS Code ignores, so
    x11keys presses the keys with XTest.
    """
    if is_wayland():
        keyboard.send_keys(f"<ctrl>+{key}")
    else:
        x11keys.send_ctrl_key(key)


def copy_selection(keyboard):
    """Copy the selection with Ctrl+C and return it, or "" if nothing is selected."""
    clear_clipboard()
    send_ctrl_key(keyboard, "c")
    deadline = time.monotonic() + COPY_TIMEOUT
    while time.monotonic() < deadline:
        text = read_clipboard()
        if text:
            return text
        time.sleep(0.05)
    return ""


def notify(message):
    subprocess.run(["notify-send", "--app-name=Links", "--expire-time=4000", "Links", message])


def link_hotkey(make_links, mode, keyboard):
    missing = missing_clipboard_tool()
    if missing:
        notify(f"Error: {missing} is not installed. See LINUX.md.")
        return
    old_text = read_clipboard()
    selection = copy_selection(keyboard)
    from_clipboard = not selection.strip()
    try:
        links = make_links(old_text if from_clipboard else selection)
        if mode == "html":
            copy_html(links["html"], links["markdown"])
            notify(f"Copied {links['markdown']}\nPress Ctrl+V.")
        elif from_clipboard:
            write_clipboard(links["markdown"])
            notify(f"Copied {links['markdown']}\nPress Ctrl+V.")
        else:
            write_clipboard(links["markdown"])
            send_ctrl_key(keyboard, "v")
            # Give the app time to read the clipboard before it changes back.
            time.sleep(PASTE_DELAY)
            restore(old_text)
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as e:
        restore(old_text)
        notify(f"Error: {e}")


def page_hotkey(mode, window):
    """Copy a link to the page in the active browser window.

    Does not press keys or read the selection. markdown mode copies the
    Markdown link, and html mode copies the HTML link with the Markdown
    link as plain text. On error, shows a notification and does not change
    the clipboard.
    """
    missing = missing_clipboard_tool()
    if missing and mode != "html":
        notify(f"Error: {missing} is not installed. See LINUX.md.")
        return
    try:
        title, url = page_link.page_from_window(window.get_active_class(), window.get_active_title())
        links = page_link.page_links(title, url)
        if mode == "html":
            copy_html(links["html"], links["markdown"])
        else:
            write_clipboard(links["markdown"])
        notify(f"Copied {links['markdown']}\nPress Ctrl+V.")
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as e:
        notify(f"Error: {e}")


def restore(text):
    if text:
        write_clipboard(text)
    else:
        clear_clipboard()
