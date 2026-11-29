"""Press Ctrl+<key> on X11 with the XTest extension.

Upstream AutoKey sends keys on X11 as synthetic events (XSendEvent), and
some apps, for example VS Code, ignore them. XTest events look like real
keys to every app. But an XTest key also gets the modifiers that the
user still holds, and AutoKey grabs the keyboard until the hotkey key
goes up, so send_ctrl_key first waits until only Ctrl is down.
"""

import time

RELEASE_TIMEOUT = 3.0

# Keys that the user can hold down after the hotkey. Ctrl is not here,
# because Ctrl+<key> is what we send.
CONTROL_KEYSYMS = ["Control_L", "Control_R"]


def keys_down(keymap):
    """Return the keycodes that are down in a query_keymap() result."""
    return {i * 8 + bit for i, byte in enumerate(keymap) for bit in range(8) if byte & (1 << bit)}


def wait_for_release(display, allowed, timeout=RELEASE_TIMEOUT):
    """Wait until only the keycodes in allowed are down. Return True if they are."""
    deadline = time.monotonic() + timeout
    while True:
        if keys_down(display.query_keymap()) <= allowed:
            return True
        if time.monotonic() > deadline:
            return False
        time.sleep(0.02)


def keycodes(display, keysym_name):
    from Xlib import XK

    keysym = XK.string_to_keysym(keysym_name)
    return {code for code, _ in display.keysym_to_keycodes(keysym)}


def send_ctrl_key(key):
    """Press Ctrl+key, after the user has released the other keys."""
    from Xlib import X, XK, display as xdisplay
    from Xlib.ext import xtest

    d = xdisplay.Display()
    try:
        control = set()
        for name in CONTROL_KEYSYMS:
            control |= keycodes(d, name)
        wait_for_release(d, control)
        ctrl = d.keysym_to_keycode(XK.string_to_keysym("Control_L"))
        code = d.keysym_to_keycode(XK.string_to_keysym(key))
        for event_type, keycode in ((X.KeyPress, ctrl), (X.KeyPress, code), (X.KeyRelease, code), (X.KeyRelease, ctrl)):
            xtest.fake_input(d, event_type, keycode)
            d.sync()
    finally:
        d.close()
