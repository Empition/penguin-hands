# How it works

Technical description. For a simple one, see [the picture in the README](../README.md#how-it-connects) and the [easy guide](EASY-GUIDE.md).

```text
Claude app  --(MCP: text over stdin/stdout)-->  penguinhands serve
                                                   |-- question window (separate process)
                                                   |-- terminal: bash, or bash in a bubblewrap sandbox
                                                   |-- administrator: pkexec, after your password
                                                   |-- mouse and keyboard: KDE's remote desktop portal
                                                   |-- screenshots: Spectacle
                                                   '-- orange edge (separate process, Wayland)
```

The Claude app starts `penguinhands serve` as a local tool and talks to it over standard input and output. There is no server on the network.

## The tools Claude gets

| Tool | What it does | Needs |
|---|---|---|
| `start_session` | shows the question window | control is on |
| `run_command` | one bash command | Terminal: Read only or Full |
| `run_admin` | one command as root | Administrator commands: Ask |
| `screenshot` | a picture of one monitor | Screen: View or Full |
| `click`, `type_text`, `press_key`, `scroll` | mouse and keyboard | Screen: Full |
| `stop_session` | ends all access | |

## A command, step by step

1. `Server.need`: is there a session you allowed, is control on, is time left, do the settings allow this tool?
2. `check_command`: does the text contain something that is always blocked?
3. If it can delete (or change, depending on your setting), the question window appears.
4. After a yes, step 1 is repeated.
5. The command runs, in the sandbox if your settings are restricted.
6. While it runs, the emergency stop, Stop in the chat, the time limit and the output size are checked.
7. The output is shortened to about 12,000 characters and returned.

## Parts of the code

| Part | Task |
|---|---|
| `session_minutes`, `require_enabled`, `switch` | the on/off switch |
| `log` | the log, readable only by you, renamed to `.old` at 2 MB |
| `read_outputs`, `crop_box`, `capture`, `encode_picture` | monitors and screenshots |
| `Overlay`, `cmd_sign`, `Sign` | the orange edge on the screen in use, and Claude's arrow. Other screens get no layer at all |
| `Portal.borrow`, `user_pointer` | the borrowed pointer: KDE has one real pointer, so a small KWin script reports its place, it jumps to the target for the click and goes back. It waits up to 1.5 s for a moment in which you do not move the mouse. Not given back with "focus follows mouse", or when Claude asks for `stay` (menus that close without the mouse) |
| `Portal` | KDE's permission, mouse, keyboard, clipboard |
| `check_text`, `parse_combo` | what may be typed and pressed |
| `CHOICES`, `DEFAULTS`, `PROFILES`, `clean_settings` | the settings; anything damaged falls back to the safest value |
| `ask_window`, `show_question`, `make_window` | the questions |
| `OnTop` | asks KWin to keep the question on top, because Wayland ignores that wish |
| `call_user` | notification and sound |
| `make_settings_window`, `cmd_settings`, `finish_settings` | the settings window |
| `check_command`, `sandbox_command` | text rules and sandbox |
| `Guard`, `sweep` | keep startup files closed while a sandboxed command runs, and tidy up afterwards |
| `ROOT_RUNNER` | runs as root after your password, stops the command when access ends |
| `clean_output`, `read_output`, `end_group` | output and stopping processes |
| `Server` | the session, the tools and the messages from the app |
| `check_before_install`, `missing_parts` | stop before anything is written, if something is missing |
| `cmd_install`, `cmd_uninstall`, `cmd_check` | installing, removing, checking |

## Files it writes

| File | Why |
|---|---|
| `~/.local/bin/penguinhands` | the program (a copy of `penguinhands.py`) |
| `~/.local/bin/penguinhands-env` | a small script that gives it your desktop's session settings |
| `~/.config/Claude/claude_desktop_config.json` | one entry `penguinhands` is added; a backup is made first |
| `~/.config/penguinhands/settings.json` | your settings |
| `~/.config/penguinhands/screen-permission` | KDE's token, only if you choose "One click" |
| `~/.local/state/penguinhands/enabled` | the switch: missing means off |
| `~/.local/state/penguinhands/penguinhands.log` | the log. It contains the commands, so it can contain private text |
| `~/.local/state/penguinhands/settings.lock`, `on-top-*.js` | small working files |
| `~/.local/share/applications/penguinhands.desktop` | the start menu entry for the settings |
| `~/.local/share/applications/penguinhands-stop.desktop` | the start menu entry "Penguin Hands STOP" |

Screenshots are kept in a temporary folder in memory (`$XDG_RUNTIME_DIR`) and removed at once.

## Programs it starts by itself

`spectacle`, `kscreen-doctor`, `kwin_wayland --version`, `notify-send`, `pw-play` or `paplay`, `bwrap`, `bash`, `pkexec`, `systemctl --user show-environment`, and for installing and removing `pgrep` and `xdg-user-dir`.
