# How to verify Penguin Hands

Nothing here needs Penguin Hands to be installed. Do as much as you like.

## 0. Is it the file that was tested?

```bash
sha256sum penguinhands.py
```

Compare the result with the [changelog](../CHANGELOG.md). The [installation](EASY-GUIDE.md#install-it) does this by itself. It shows that you have the file that was published here. It does not protect you if someone has taken over the GitHub account, because that person could change the checksum too.

## 1. Read it

The whole program is `penguinhands.py`. Good places to start:

| Question | Look for |
|---|---|
| Can a tool run without my click? | `Server.need` |
| What happens if I don't answer? | `ask_window`, `show_question` |
| What makes the red window appear? | `DELETES`, `Server.run` |
| What is always blocked? | `check_command`, `SECRET_TEXT`, `OWN_TEXT`, `NEVER` |
| What does the sandbox hide? | `sandbox_command` |
| When does overwriting ask? | `Overwrites` |
| How are startup files protected? | `Guard`, `STARTUP_FILES`, `STARTUP_DIRS` |
| What runs as root? | `Server.admin`, `ROOT_RUNNER` |

## 2. No network code

```bash
grep -nE 'AF_INET|urllib|http\.client|requests|urlopen|\.listen\(' penguinhands.py
```

This should print nothing. The only `socket` in the file is a local Unix socket to your own desktop (Wayland), used to draw the orange edge.

## 3. No hidden code

```bash
grep -nE 'b64decode|exec\(|compile\(|__import__|marshal|pickle' penguinhands.py
```

You should see five lines: one text pattern (`re.compile`), Qt's `.exec()` twice, which shows a window, and `__import__` twice, in `missing_parts` and `cmd_check`, which test whether three known Python packages are installed. `base64.b64encode` is used to pass screenshots to the app.

## 4. Run the tests

They use throwaway folders, not your settings. Needs `bubblewrap`, `node` and `procps`. Run them as a normal user, not as root:

```bash
for t in docs box startup overwrite pointer run win fuzz realask; do python3 tests/$t.py penguinhands.py; done
```

| File | What it tests |
|---|---|
| `docs.py` | the checksum in the guide belongs to this program |
| `pointer.py` | the mouse, the orange arrow and the orange edge, also with full-screen programs |
| `overwrite.py` | replacing files asks, everyday commands do not |
| `startup.py` | attacks on startup files from inside the sandbox, and everyday work that must keep working. Run it as a normal user, not as root |
| `box.py` | the restricted modes with the real sandbox, planted "secret" files, and a real D-Bus on an abstract socket |
| `run.py` | the server: refusals, time limits, output, emergency stop, closing |
| `win.py` | the windows, the settings, installing and removing |
| `fuzz.py` | 1,200 random and malformed calls |
| `realask.py` | the real question window: seven ways of deleting and six kinds of broken window must never count as yes |

KDE's own parts (screen permission, Spectacle, polkit) are **simulated** in the tests. Two small notes: the tests stop leftover processes named `yes` with `pkill`, and `fuzz.py` and `box.py` start many short commands.

## 5. Watch it work

After installing, start with the profile **Look, don't touch** and look at the log:

```bash
~/.local/bin/penguinhands log
```

To see that the running program has no network connection:

```bash
ss -tunp | grep -i penguinhands
```

This should print nothing. A *command* that Claude runs can use the network when the terminal is set to Full.

## 6. Check what the installer changed

`install` writes only the files listed in [How it works](HOW-IT-WORKS.md#files-it-writes). It makes a backup of the Claude app's settings file first and prints its name. Compare them:

```bash
diff ~/.config/Claude/claude_desktop_config.json.backup-* ~/.config/Claude/claude_desktop_config.json
```
