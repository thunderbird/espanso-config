# CLAUDE.md

Project decisions for Claude Code sessions on macOS, Windows, and Linux. README.md, WINDOWS.md, and LINUX.md describe use and install.

## Layout

- `scripts/*.py` are uv scripts with inline dependencies (only `pyperclip`). macOS and Windows share them.
- `match/` and `scripts/run_uv_script.sh` are for macOS only. `windows/match/` is for Windows only, with the same file names and triggers.
- If the window title contains "Zendesk" and the program is a browser (`filter_exec`), `config/zendesk.yml` and the `_zendesk_html.yml` files make `:ghl`, `:zdl`, and `:bugl` expand to HTML. Espanso does not load match files that start with `_` by default.
- The title filter alone is not enough: VS Code puts the first line of an untitled file in the window title, so a `:zdl` link there made VS Code get HTML.
- Markdown link text escapes only backslashes and unpaired brackets. Paired brackets, as in `[Thundermail] summary`, stay as they are.
- Triggers: `:ghl` and `:ghhtml` for GitHub issues, `:zdl` and `:zdhtml` for Zendesk tickets (`tbpro.zendesk.com` only), `:bugl` and `:bughtml` for Mozilla Bugzilla bugs (public bugs only), `:hamburger` for the text `Thunderbird app menu {menu ☰}`, `:warmgreet` for one of four Thundermail greetings at random (espanso `random` var), `:warmclose` for one of four Thundermail closings at random, `:uwrote` for `You wrote:` and the clipboard text with `> ` at the start of each line (`>` alone on an empty line).
- Tests: `uv run --with pytest --with pyperclip pytest tests`.
- `macos/shortcuts/` has the macOS Quick Actions (issues #14, #17, #22, #26, #31, and #37) and the script that builds and signs them. Do not edit the `.shortcut` files. Change `build_shortcuts.py` or a `.js` file and run `build_shortcuts.py`. It rewrites all files, so restore the `.shortcut` files that you did not change. Restore them by name, because a pattern such as `shortcut` also matches the `.js` files in `macos/shortcuts/`.
- The `.js` files run with `osascript -l JavaScript`, so you can test them in the terminal. The build puts `zendesk_link.js`, `github_link.js`, `bugzilla_link.js`, and `notion_link.js` in single quotes in a shell script, so they must not contain single quotes.

## Quick Action decisions

- Keys: Command-Control-Z for Zendesk, Control-Command-G for GitHub, Control-Command-H for Bugzilla, Control-Command-Y for Notion, and Control-Command-L for the page link. Add Shift for the HTML version. Windows uses the same letters with Ctrl+Win. Bugzilla does not use B, because Windows uses Shift+Ctrl+Win+B to restart the graphics driver. It does not use U, because Gmail blocks Shift-Control-Command-U. Notion does not use N, because Zoom and terminal apps take Control-Command-N. The user found Control-Command-Y and Shift-Control-Command-Y free in Gmail. KeyGap does not know Gmail keys, so test a new HTML key in Gmail in Firefox. If the key does nothing, start the Quick Action from the Services menu to find out if the key or the Quick Action is the problem. KeyGap showed Control-Command-L as free in all tested apps except Warp, which the user does not use. But Safari takes Control-Command-L, also with the focus in the address bar, and we did not find the Safari command. The user and colleagues use Safari little, so the README tells Safari users to press Shift-Control-Command-L, which copies the Markdown link as plain text too. KeyGap showed Command-Control-Z and Control-Command-H as free in Firefox, Safari, Chrome, Warp, iTerm, Terminal, Notion, and VS Code.
- The Markdown Quick Actions replace the selection. The HTML Quick Actions copy the link and do not change the selection, and the user presses Command-V. This is the only method that worked in Gmail in Firefox.
- The Quick Actions do not use espanso, uv, or Python, because a Quick Action does not get the login shell `PATH`.
- The Zendesk Quick Actions (#31) use the first number in the selection and ignore the text before it. Text after the number goes in the link text: `12345 blah blah` gives `Zendesk ticket #12345: blah blah`. A ticket URL followed by text gives the same link. Escaping and this text need `zendesk_link.js`, so the Zendesk Markdown Quick Action also needs "Allow Running Scripts". `:zdl` and `scripts/zd_ticket_link.py` do not change. The Windows hotkeys in #29 must do the same.
- If `/opt/homebrew/bin/gh` or `/usr/local/bin/gh` exists, the GitHub Quick Actions use its token. Other ways to give a token are still open.
- The Bugzilla Quick Actions accept the long URL, `bugzil.la/N`, a bare number, and `bug N` in any case, because Mozilla has only one Bugzilla. `:bugl` and `scripts/bugzilla_link.py` still accept only URLs. A change there needs a test on Windows too.
- The Notion Quick Actions (#37) show only the last 8 hex characters of the 32-character page ID in the link text, to avoid sideways scrolling. The link target keeps the full ID, because Notion does not accept a shorter ID. The title comes from the URL slug, because most Notion pages are private and the Notion API needs a token. Notion "Copy link" gives `https://app.notion.com/p/<workspace>/<slug>-<id>?source=copy_link`, so the script accepts `notion.so`, `notion.com`, `app.notion.com`, and `notion.site` (#39). The script removes the query (`?pvs=4`), keeps a `#` block link, and links to the `?p=<id>` page of a database peek. There is no espanso macro for Notion.
- The README documents import and building by hand, because we do not know whether colleagues can import the files.
- The page Quick Actions (#26) get no input, so they work without a selection, and they only copy the link. Safari and Chrome give the tab title and URL with AppleScript. Firefox gives only the window title, with " — <profile name>" if there is more than one profile. The Quick Action finds the most recent URL with this title in a copy of `places.sqlite` and `places.sqlite-wal` of each open profile. A profile is open if its `places.sqlite-wal` is not empty. Firefox cuts the page title in the window title to 256 characters, so a title with 250 or more characters also matches a history title that starts with it (#56). The user chose this over keystrokes, because keystrokes need Accessibility permission (see below). `page_link.js` runs in a "Run JavaScript for Mac Automation" action (`runjavascriptforautomation`, parameter `Script`). For a SUMO knowledge base URL (`support.mozilla.org/kb` or `support.mozilla.org/<locale>/kb`, #47), the link text starts with `SUMO KB Article: `, ` Help` goes away from the end, `Thunderbird` after the last ` | ` becomes `TB`, and the URL loses the locale. `page_link.js format <title> <url>` prints both links without the browser or the clipboard, for `tests/test_page_link_js.py`. `page_link.js firefox-sql <window title>` prints the Firefox history query, and the tests run it on an in-memory `moz_places` table. To test a lookup in the real history without the front window, copy `page_link.js` without its `run` function to a temporary file, add a `run` that returns `JSON.stringify(firefoxHistoryUrl(firefoxTitles(argv[0])))`, and give it the window title. Read the window title with `Application("Firefox").windows[0].name()`.
- Windows uses AutoHotkey v2 for the same hotkeys. Issue #29 covers all of them and replaces #15, #18, and #23. The Zendesk hotkeys came first, because colleagues wanted them first. `windows/autohotkey/links.ahk` has the hotkeys. Each link type has its own `.ahk` file with pure functions, which `tests/test_*_ahk.py` runs from stdin with `AutoHotkey64.exe /ErrorStdOut=UTF-8 *`. The script must not run as a test, because `#SingleInstance Force` would stop the running copy.
- In Google Docs on Windows, Ctrl+Win+Z replaces the selection, because the hotkey gets the selection with Ctrl+C. On macOS, Google Docs gives the Quick Action an empty selection. In Slack, Ctrl+Win+Z inserts the Markdown text, but Slack shows it as plain text, so Slack users press Shift+Ctrl+Win+Z and then Ctrl+V.
- AutoHotkey prints nothing to a Git Bash pipe. Run it from Python or PowerShell. winget installs it per user in `%LOCALAPPDATA%\Programs\AutoHotkey\v2`.

## macOS Shortcuts facts that caused bugs

- The "begins with" condition needs a parameter name that we did not find. To test text, use "Match Text" and the "has any value" condition (`WFCondition` 100).
- Shortcuts imports a file with the name of an existing shortcut as "<name> 1". Delete the old shortcut first, and add the keyboard shortcut again.

- Some action fields take only a variable, for example `WFHTML` of "Make Rich Text from HTML" and `Input` of "Run Shell Script". A text value with a variable in it (`WFTextTokenString`) leaves the field empty. Use `WFTextTokenAttachment`.
- To find the parameter names of an action, search the dyld shared cache in `/System/Volumes/Preboot/Cryptexes/OS/System/Library/dyld/` for the action name, for example `Run Shell Script (Action Name)`.
- Firefox ignores rich text that a Quick Action returns. "Copy to Clipboard" copies rich text only as UTF-16 `public.html`, and Gmail in Firefox pastes nothing. For this reason, the HTML Quick Action copies UTF-8 HTML and plain text with `NSPasteboard` in a shell script.
- A Quick Action with no output does not change the selection.
- Google Docs gives a Quick Action an empty selection, also from the Services menu. Gmail gives the selected text. For this reason, if the selection is empty, `zendesk_link.js`, `github_link.js`, `bugzilla_link.js`, and `notion_link.js` use the plain text on the clipboard. In markdown mode, they then also copy the Markdown link, so that Command-V pastes it.
- In VS Code, a Markdown Quick Action adds a `]` at the end, because "editor.autoSurround" puts brackets around the selection when the link starts with `[`. Set `"editor.autoSurround": "quotes"` in VS Code.
- The Services key of a Shift shortcut is in `defaults read pbs NSServicesStatus`, for example `@^$H`. Old entries stay there after you delete a shortcut. The case of the letter did not matter.
- "Run Shell Script" keeps the newline that `osascript` adds after the result, and the Markdown link then ends with a newline. The scripts use `printf %s "$(osascript ...)"` to remove it.
- A Quick Action that presses keys with System Events needs Accessibility permission. In "Run Shell Script", macOS asks it for `osascript`, and permission for `osascript` lets every script press keys. In "Run JavaScript for Mac Automation", macOS asks it for "Shortcuts", but this is `BackgroundShortcutRunner.xpc` in `WorkflowKit.framework`, and System Settings does not accept it in the Accessibility list. Permission for Shortcuts.app or Shortcuts Events.app does not help.
- In JavaScript for Automation, `doShellScript` returns lines that end with `\r`.
- "Run Shell Script" needs Shortcuts > Settings > Advanced > "Allow Running Scripts".
- `NSURLConnection` in JavaScript for Automation crashes `osascript` (exit code 139). `github_link.js` calls `curl` with `doShellScript`.
- `shortcuts sign` uses an Apple server and sometimes times out. Run the build again.
- `shortcuts run -i <file>` gives the Quick Action a file, not text. "Get Text from Input" then gives the file path, so the GitHub Quick Actions fail in the terminal. Test them with a real selection.
- `shortcuts run` and the importing of a file work from the terminal. Adding a shortcut, deleting it, and testing a keyboard shortcut need a person, because the terminal has no Accessibility permission.

## Espanso facts that caused bugs

- In `shell` vars, espanso sets the environment variable `$CONFIG`. It replaces `%CONFIG%` only in `script` var args.
- Espanso 2.2.1 crashes on an empty expansion. Every macro must print something, also on errors.
- If the program exits with a nonzero code or writes anything to stderr, a `script` var fails. The Windows files use `ignore_error: true`, so the scripts must print errors to stdout and keep stderr empty.
- On macOS, a `script` var does not get the login shell `PATH`, so espanso cannot find uv. For this reason, macOS uses `shell` vars with `run_uv_script.sh`, and Windows uses `script` vars.
- On Windows, espanso runs `shell` vars in PowerShell.
- After an HTML expansion, espanso restores only plain text to the clipboard. For this reason, `--html` mode does not change the clipboard.
- Test a match without typing: `espanso match list -t --title "<window title>"`. To load other files, set `ESPANSO_CONFIG_DIR` to a temporary folder.
- Espanso watches its own config folder, not the repo files behind the symlinks. After you change a linked file, run `espanso restart`.
- On Windows, `espanso` is a GUI program and prints nothing in PowerShell, also with a pipe. `$config = espanso path config` was empty, so the install copied the scripts to `C:\scripts`. Use `espansod <command> | Out-String`.
- On Windows, espanso ignores keystrokes from Synergy and similar software, because they have no HID device. The Windows laptop uses Synergy, so its `default.yml` has `win32_exclude_orphan_events: false`.
- `%CONFIG%` is the espanso config root (`%APPDATA%\espanso` on Windows), not its `config` subfolder. The scripts go in `%CONFIG%\scripts`.

## Linux decisions and facts that caused bugs

- Issue #49 ports the link hotkeys to Ubuntu with GNOME on Wayland. It uses AutoKey for Wayland (the dlk3 fork, from the PPA `daveking.com/autokey-wayland-ppa`), because upstream AutoKey works only on X11. AutoKey needs its GNOME extension, the `input` group, and the udev rule for `/dev/uinput`. The `input` group lets every program of the user read and press keys.
- Zendesk came first: Ctrl+Super+Z and Shift+Ctrl+Super+Z, with the same rules as #31 and #29. `linux/autokey/zendesk_link.py` and `markup.py` have pure functions, which `tests/test_zendesk_link_linux.py` tests. `links.py` has the hotkey logic. `Links/` is the AutoKey folder. Link it as `~/.config/autokey/data/Links`. The scripts in `Links/` reload the repo modules, so a change works without an AutoKey restart. A change to a `.json` file needs a restart.
- AutoKey reports the Super key as `<left_meta>`, so the `.json` files use `<meta>`. With `<super>`, the hotkey does nothing, and the key goes to the app.
- AutoKey sorts the modifiers and compares the lists, so keep them sorted in the `.json` files.
- The GitHub hotkeys (#54) are Ctrl+Super+G and Shift+Ctrl+Super+G. They use `link_hotkey`, as the Zendesk hotkeys do. `github_link.py` has the rules of `github_link.js` and `scripts/gh_issue_link.py`, and gets the token from `GITHUB_TOKEN`, `GH_TOKEN`, or `gh auth token`. It also looks for `gh` in fixed paths, because AutoKey can have a shorter `PATH` than the login shell.
- The page link hotkeys (#51) are Ctrl+Super+L and Shift+Ctrl+Super+L. GNOME uses Super+L to lock the screen, but not these. They only copy the link, as on macOS. `page_link.py` gets the window class and title from AutoKey and finds the URL of the most recent visit with this title in a copy of the browser history, with the same link text rules as `page_link.js`. Snap Firefox has the window class `firefox_firefox` and the title suffix ` — Mozilla Firefox`. On Linux, a Firefox profile is open if its `lock` symlink points to `<host>:+<pid>` of a running process. A non-empty `places.sqlite-wal` is not enough, because a crashed profile keeps it. Chrome uses a rollback journal, not WAL, so the script copies only `History`.
- `wl-copy` offers only one type. `copy_html.py` offers `text/html` and plain text with GTK 4, and it uses the X11 backend in a detached process, because GNOME lets an X11 program own the clipboard without a focused window. `os.fork` after the `gi` import failed, so the script starts itself again with `--serve`.
- Through the X11 bridge of GNOME, the bare `text/plain` type gives UTF-8 that was encoded twice (`cafÃ©`). `text/plain;charset=utf-8` and `UTF8_STRING` are correct. VS Code (Electron) and Gmail in Firefox paste correctly.
- `autokey-gtk -v` writes every keystroke to its log. Use it only for tests, and delete the log after.

## Workflow

- Two Claude Code sessions can run at the same time: one on macOS, one on Windows 11 in native PowerShell. Do not use WSL, because espanso on Windows runs Windows programs.
- Use one short-lived branch and pull request for each issue, and merge with a merge commit. Do not keep long-lived platform branches, because the folders separate the platforms.
- Give each session a different issue, so that the sessions do not change the same files.
- Test changes to `scripts/*.py` on both systems before you merge.
- Issue #9 is the Windows test checklist.
- CONTRIBUTING.md tells a colleague, for example a Windows user, how to work on an issue with Claude Code. Update it when the workflow changes.
